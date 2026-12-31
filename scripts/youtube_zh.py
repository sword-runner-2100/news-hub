"""YouTube 的抓取、合并、存量补译和检查共用这套中文判定。"""
import hashlib
import http.client
import json
import os
import re
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from fetch_news import _protect, _restore

CACHE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "inbox", "yt-translation-cache.json")
HAN = re.compile(r"[\u3400-\u9fff]")
# 只豁免历史上人工核实过的型号及无法确认原意的零散短句。
SKIP_TEXTS = {"RTX 5090 A $12.000 含 Amazon", "Indiayil ninn engnai maniyu cheyyum？",
              "Indiayil ninn engnai மானியு cheyyum？"}


def needs_translation(text):
    text = str(text or "").strip()
    if not text or text in SKIP_TEXTS:
        return False
    clean = re.sub(r"https?://\S+|(?:^|\s)[#@]\S+", " ", text)
    # 不用有限语种白名单，以免漏掉孟加拉语、阿姆哈拉语等。
    if not HAN.search(clean):
        return any(ch.isalpha() for ch in clean)
    if re.search(r"[ぁ-ヿ가-힣]", clean):
        return True
    # 保留中文里的品牌和型号，同时识别夹在中文内的整句外文。
    return bool(re.search(r"(?:[a-zA-Z]{2,}[ ,.!?]+){6}[a-zA-Z]{2,}|[^\W\d_a-zA-Z\u3400-\u9fff]{8,}", clean))


def chinese(text):
    return bool(HAN.search(str(text or ""))) and not needs_translation(text)


def description_key(text):
    """用简介原文判断作者是否修改过内容，不把整段推广原文重复放到网页。"""
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:24]


def fields(videos):
    """先处理标题与简介，再处理完整总结、评论讨论与已采集评论。禁止修改 titleOriginal。"""
    for v in videos:
        for key in ("title", "intro", "aiSummary"):
            if v.get(key):
                yield v, key
        summary = v.get("summary")
        if isinstance(summary, dict):
            for sec in summary.get("sections") or ():
                if isinstance(sec, dict) and sec.get("text"):
                    yield sec, "text"
            for row in summary.get("timeline") or ():
                if isinstance(row, dict) and row.get("s"):
                    yield row, "s"
            for key in ("basisText", "coverage"):
                if summary.get(key):
                    yield summary, key
        tendency = v.get("tendency")
        if isinstance(tendency, dict):
            for key in ("reason", "scope"):
                if tendency.get(key):
                    yield tendency, key
        elif v.get("summary") and isinstance(v.get("summary"), str):
            yield v, "summary"
    for group, key in (("briefPoints", "s"), ("summaryPoints", "s"), ("chapters", "name"),
                       ("topComments", "text"), ("comments", "text")):
        for v in videos:
            for row in v.get(group) or ():
                if isinstance(row, dict) and row.get(key):
                    yield row, key
    for v in videos:
        for block in v.get("discussion") or ():
            if not isinstance(block, dict):
                continue
            for key in ("topic",):
                if block.get(key):
                    yield block, key
            if isinstance(block.get("points"), list):
                for row in block["points"]:
                    if isinstance(row, dict) and row.get("s"):
                        yield row, "s"
                    elif isinstance(row, str) and row:
                        # 兼容字符串要点：用临时容器参与翻译后回写由调用方完成，暂不修改。
                        pass
            if block.get("s"):
                yield block, "s"


def request_zh(text):
    query = urllib.parse.urlencode(dict(client="gtx", sl="auto", tl="zh-CN", dt="t", q=text))
    req = urllib.request.Request("https://translate.googleapis.com/translate_a/single?" + query,
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as resp:
        return "".join(seg[0] for seg in json.load(resp)[0] if seg and seg[0]).strip()


def translate(text, deadline):
    guarded, slots = _protect(text)
    for attempt in range(2):
        if time.monotonic() >= deadline:
            break
        if attempt:
            time.sleep(0.45)
        try:
            # 占位符有时干扰短标题的语种识别，第二次用原句。
            out = request_zh(text if attempt else guarded)
            if not attempt and slots:
                if not all(key in out for key in slots):
                    continue
                out = _restore(out, slots)
            if out != text and chinese(out):
                return out
        except (http.client.HTTPException, OSError, ValueError, TypeError, IndexError, KeyError):
            continue
    return None



def request_zh_many(texts):
    """批量翻译评论碎片：免费网页接口支持多个 q 参数，失败时由调用方降级。"""
    params = [("client", "dict-chrome-ex"), ("sl", "auto"), ("tl", "zh-CN")]
    for text in texts:
        params.append(("q", text[:1500]))
    req = urllib.request.Request(
        "https://clients5.google.com/translate_a/t?" + urllib.parse.urlencode(params),
        headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.load(resp)
    if not isinstance(data, list) or len(data) != len(texts):
        raise ValueError("批量翻译数量不匹配")
    return [row[0] if isinstance(row, list) and row else (row if isinstance(row, str) else "")
            for row in data]


def pending(videos):
    return list(dict.fromkeys(row[key] for row, key in fields(videos) if needs_translation(row[key])))


def translate_videos(videos, *, workers=4, limit=0, budget=70, cache_path=CACHE_PATH):
    """限时重试，缓存仅保存合格的中文结果。失败的原文留待下一轮。"""
    todo = pending(videos)
    if not todo:
        return 0
    try:
        with open(cache_path, encoding="utf-8") as f:
            cache = json.load(f)
        if not isinstance(cache, dict):
            cache = {}
    except (OSError, ValueError):
        cache = {}
    missed = [s for s in todo if not chinese(cache.get(s))]
    if limit:
        missed = missed[:limit]
    if missed:
        deadline = time.monotonic() + budget
        if len(missed) > 25:
            # 评论量大时先走多参数批量接口；失败的片段再用逐条翻译收尾。
            chunks, cur, size = [], [], 0
            for text in missed:
                add = len(text) + 1
                if cur and (size + add > 1500 or len(cur) >= 20):
                    chunks.append(cur); cur, size = [], 0
                cur.append(text); size += add
            if cur:
                chunks.append(cur)
            batch_deadline = min(deadline, time.monotonic() + budget * 0.65)
            def run_chunk(chunk):
                if time.monotonic() >= batch_deadline:
                    return []
                try:
                    return list(zip(chunk, request_zh_many(chunk)))
                except (http.client.HTTPException, OSError, ValueError, TypeError, KeyError):
                    return []
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for pairs in pool.map(run_chunk, chunks):
                    for src, result in pairs:
                        if result and result != src and chinese(result):
                            cache[src] = result
            missed = [s for s in missed if not chinese(cache.get(s))]
        if missed and time.monotonic() < deadline:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for src, result in zip(missed, pool.map(lambda s: translate(s, deadline), missed)):
                    if result:
                        cache[src] = result
        try:
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)
            tmp = cache_path + ".%s.tmp" % os.getpid()
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False)
            os.replace(tmp, cache_path)
        except OSError as exc:
            print("[WARN] 翻译缓存写入失败：%s" % exc)
    changed = 0
    for obj, key in fields(videos):
        src = obj[key]
        if needs_translation(src) and chinese(cache.get(src)):
            obj[key] = cache[src]
            changed += 1
    # 评论保留原文并标注数字不一致或未译出的情况，避免把失真译文当作确定分析。
    for video in videos:
        if not isinstance(video, dict):
            continue
        for c in video.get("comments") or ():
            if not isinstance(c, dict) or not c.get("orig") or not c.get("text"):
                continue
            src, dst = str(c["orig"]), str(c["text"])
            if dst == src or not chinese(dst):
                c["uncertain"] = True
            elif sorted(re.findall(r"\d+", src)) != sorted(re.findall(r"\d+", dst)):
                c["uncertain"] = True
    left = pending(videos)
    print("[翻译] 写入 %d 处中文，剩余 %d 个片段下次重试" % (changed, len(left)), flush=True)
    if left and os.environ.get("GITHUB_ACTIONS"):
        print("::warning::YouTube 仍有 %d 个片段待翻译，已保留原文" % len(left))
    return changed
