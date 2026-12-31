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
    """先处理标题与简介，再处理分点、评论提炼和热评。禁止修改 titleOriginal。"""
    for v in videos:
        for key in ("title", "intro", "aiSummary", "summary"):
            if v.get(key):
                yield v, key
    for group, key in (("briefPoints", "s"), ("discussion", "s"),
                       ("summaryPoints", "s"), ("chapters", "name"), ("topComments", "text")):
        for v in videos:
            for row in v.get(group) or ():
                if isinstance(row, dict) and row.get(key):
                    yield row, key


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
    left = pending(videos)
    print("[翻译] 写入 %d 处中文，剩余 %d 个片段下次重试" % (changed, len(left)), flush=True)
    if left and os.environ.get("GITHUB_ACTIONS"):
        print("::warning::YouTube 仍有 %d 个片段待翻译，已保留原文" % len(left))
    return changed
