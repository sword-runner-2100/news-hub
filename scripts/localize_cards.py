"""云端后处理。翻译接口不可用时用本地模型，封面仅添加网页标注，图片不入库。"""
import hashlib
import json
import os
import re
import subprocess
import time
import urllib.request
from pathlib import Path

from product_feedback import build_feedback
from update_youtube import HTML_PATH, START_MARK, END_MARK, balanced_object, eval_js_object, inline_json
from youtube_zh import chinese, fields, pending

# 固定只含数据的模型快照。下载失败时保留原文，下一次任务还会重试。
REVISION = "71ff251591f41fa743595db5577a144460d77296"
MODEL_URL = "https://huggingface.co/mydubber-org/m2m100-418M-ct2-int8/resolve/" + REVISION
FILES = {
    "config.json": "72901fbd8abd89fb5cf4a388f26fc681f5c4c58a1e1a88b30b879f107270e7ee",
    "shared_vocabulary.json": "18916ac68f9ac8fbd5250ca603dcb3861aac8672924d93a8dadc82eb3147f941",
    "sentencepiece.bpe.model": "d8f7c76ed2a5e0822be39f0a4f95a55eb19c78f4593ce609e2edbc2aea4d380a",
    "model.bin": "590e9c7e229e84de8affe7b15487660a286d3d76e44a4ca10e33099b198d9a76",
}


def model_path():
    folder = Path(os.getenv("YT_MT_DIR") or Path(HTML_PATH).parent / "inbox" / "m2m100")
    folder.mkdir(parents=True, exist_ok=True)
    for name, digest in FILES.items():
        file = folder / name
        if not file.exists():
            subprocess.run(["curl", "-fsSL", "--max-time", "115", MODEL_URL + "/" + name,
                            "-o", str(file)], check=True)
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError("模型校验失败 " + name)
    return folder


# 适用于短封面词和商品名，避免模型逐字猜测。
TERMS = {
    "temu fails": "购物翻车", "shopping fails": "购物翻车", "sawmill": "锯木机",
    "cheapest sawmill": "最便宜的锯木机", "expectation": "预期", "reality": "实物",
    "haul": "购物开箱", "temu haul": "购物开箱", "unboxing": "开箱", "review": "测评",
    "the truth": "真相", "before": "之前", "after": "之后", "checkout": "结账",
    "free gifts": "免费赠品", "free": "免费", "scam": "骗局", "delivered": "已送达",
    "warning": "警告", "test": "测试", "vs": "对比", "amazon": "亚马逊",
    "gaming console": "游戏机", "game consoles": "游戏机", "new": "新品",
    "cheapest": "最便宜的", "expensive": "昂贵的", "discount": "折扣", "price": "价格",
}


def prepare(text):
    text = re.sub(r"https?://\S+|(?:^|\s)[#@]\S+", " ", text)
    text = re.sub(r"\btemu\b", "Temu", text, flags=re.I)
    return re.sub(r"\b[A-Z]{4,}\b", lambda m: m.group().lower(), text).strip()


def acceptable(src, out):
    if not chinese(out) or re.search(r"<unk>|\ufffd|(.{2,12})\1{3,}", out, re.I):
        return False
    # 未译整词、活动代码以及数值变化不应悄悄混进中文。
    if re.search(r"[a-z]{3,}", out.replace("Temu", ""), re.I):
        return False
    return re.findall(r"\d+", src) == re.findall(r"\d+", out)


def offline(texts):
    """按需加载 CPU 模型，不向其他翻译服务发送文字。"""
    result = {}
    todo = []
    for text in dict.fromkeys(texts):
        clean = prepare(text)
        if clean.lower() in TERMS:
            result[text] = TERMS[clean.lower()]
        elif clean and not chinese(clean) and len(clean) <= 500 and not re.search(r"\S+@\S+", clean):
            todo.append((text, clean))
    if not todo:
        return result
    try:
        import ctranslate2
        import sentencepiece
        from opencc import OpenCC
        from py3langid import classify

        root = model_path()
        tok = sentencepiece.SentencePieceProcessor(model_file=str(root / "sentencepiece.bpe.model"))
        translator = ctranslate2.Translator(str(root), device="cpu", compute_type="int8", intra_threads=2)
        converter = OpenCC("t2s")
        vocab = set(json.loads((root / "shared_vocabulary.json").read_text()))
        stop = time.monotonic() + 140
        for start in range(0, len(todo), 8):
            if time.monotonic() >= stop:
                break
            batch, sources = [], []
            for raw, text in todo[start:start + 8]:
                lang = classify(text)[0]
                if re.search(r"\b(shopping|bought|bargains|works|game consoles|the|gifts)\b",text,re.I):
                    lang = "en"
                token = "__" + lang + "__"
                if token not in vocab or lang == "zh":
                    continue
                batch.append([token, *tok.encode(text, out_type=str), "</s>"])
                sources.append((raw, text))
            if not batch:
                continue
            answers = translator.translate_batch(batch, target_prefix=[["__zh__"] for _ in batch],
                                                  beam_size=3, max_decoding_length=220)
            for (raw, text), answer in zip(sources, answers):
                tokens = answer.hypotheses[0][1:]
                if len(tokens) >= 218 or "<unk>" in tokens:
                    continue
                out = converter.convert(tok.decode(tokens)).strip()
                out = re.sub(r"(?i)temu", "Temu", out)
                out = re.sub(r"(?:£|￡)\s*(\d+)", r"\1英镑", out)
                out = re.sub(r"\$(\d+)", r"\1美元", out)
                for term, cn in TERMS.items():
                    out = re.sub(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])", cn, out, flags=re.I)
                if acceptable(text, out):
                    result[raw] = out
    except Exception as exc:
        print("::warning::备用模型暂不可用：" + type(exc).__name__)
    return result


def read_covers(videos):
    """仅识别尚未处理的缩略图。只取清晰、尺寸足够的词行，限制标注范围。"""
    candidates = [v for v in videos if "coverZh" not in v
                  and re.fullmatch(r"[A-Za-z0-9_-]{11}", v.get("videoId", ""))]
    if not candidates:
        return []
    try:
        from rapidocr_onnxruntime import RapidOCR
        engine = RapidOCR(intra_op_num_threads=2)
    except Exception as exc:
        print("::warning::封面识别暂不可用：" + type(exc).__name__)
        return []
    found = []
    for v in candidates[:16]:
        try:
            url = "https://i.ytimg.com/vi/" + v["videoId"] + "/mqdefault.jpg"
            with urllib.request.urlopen(url, timeout=5) as resp:
                image = resp.read(600000)
            rows, _ = engine(image)
            labels = []
            for box, label, confidence in rows or []:
                if confidence < 0.80 or chinese(label) or label.lower() == "temu":
                    continue
                if len(label) > 65 or not re.search(r"[^\W\d_]{2}", label):
                    continue
                xs, ys = zip(*box)
                x, y = max(0, int(min(xs))-2), max(0, int(min(ys))-2)
                w = min(320, int(max(xs))+3)-x
                h = min(180, int(max(ys))+3)-y
                if w >= 25 and h >= 13 and w*h < 27500:
                    labels.append([x, y, w, h, label])
            found.append((v, labels))
        except Exception as exc:
            print("封面读取失败，留待重试：" + type(exc).__name__)
    return found


def localize(videos):
    covers = read_covers(videos)
    names = [v.get("channel") for v in videos if v.get("channel") and not v.get("channelZh")]
    texts = pending(videos)
    tr = offline(texts + [row[-1] for _, labels in covers for row in labels] + names)
    for row, k in fields(videos):
        if row[k] in tr:
            row[k] = tr[row[k]]
    for v, labels in covers:
        localized = [row[:4]+[tr[row[-1]]] for row in labels if row[-1] in tr]
        if localized or not labels:
            v["coverZh"] = localized
    for v in videos:
        if v.get("channel") in tr and not v.get("channelZh"):
            v["channelZh"] = tr[v["channel"]]
        if not (v.get("feedback") or {}).get("reviewed"):
            v["feedback"] = build_feedback(v.get("topComments"))
    print("待补译片段 %d，本轮后剩余 %d，识别封面 %d 张" % (len(texts),len(pending(videos)),len(covers)))


def main():
    path = Path(HTML_PATH)
    html = path.read_text(encoding="utf-8")
    start = html.index(START_MARK)+len(START_MARK)
    block = html[start:html.index(END_MARK, start)]
    i, j = balanced_object(block, "YOUTUBE_DATA")
    data = eval_js_object(block[i:j])
    before = inline_json(data)
    localize(data["videos"])
    after = inline_json(data)
    if before != after:
        path.write_text(html[:start+i]+after+html[start+j:], encoding="utf-8")


if __name__ == "__main__":
    main()
