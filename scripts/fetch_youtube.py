#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日新闻汇总台 —— YouTube Temu 视频抓取 + 总结脚本（YouTube Data API v3）

做什么：
    1. 搜索过去 48 小时内发布的、标题/描述含 "Temu" 的视频
       （全球各语种，不限语言/地区；两路搜索：order=viewCount 保热门 + order=date 保最新）
    2. 拉取视频详情（播放 / 点赞 / 评论数 / 时长 / 描述）
    3. 拉取每个视频的热门评论（relevance 排序 top 20）
    4. 规则式总结 —— 全部基于真实数据，不编造：
       - 内容摘要 = 视频描述摘录（去链接/推广行）+ 章节列表
       - 评论区小结 = 情绪比例（英/西语词典分类）+ 高频主题词统计
       - 热门评论 = 点赞最高的 5 条
    5. 任意语言自动检测译成中文（sl=auto，品牌名占位符保护，失败保留原文）

API 消耗：搜索 2 次（200 units）+ 详情 1 次 + 评论每视频 1 次 ≈ 210 units/天
（免费额度 10000 units/天，绰绰有余）

用法：
    python3 fetch_youtube.py                # 抓取 → 写 inbox/youtube-日期.json → 更新 index.html
    python3 fetch_youtube.py --hours 48     # 搜索时间窗（默认 48 小时）
    python3 fetch_youtube.py --max 8        # 最多保留 N 个视频（默认 8）
    python3 fetch_youtube.py --min-duration 60   # 过滤短于 N 秒的视频（默认 60，滤掉 shorts）
    python3 fetch_youtube.py --no-update    # 只生成 JSON，不改动页面
    python3 fetch_youtube.py --print        # 把结果打到标准输出，方便核对

未配置 YOUTUBE_API_KEY 时优雅跳过（exit 0），不影响 workflow 里的其他步骤。
"""

import argparse
import contextlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from youtube_brief import (author_key, brief_from_description, brief_from_transcript, build_discussion,
                           build_tendency, clean_description, comment_stats, rank_comments, valid_comment)
from youtube_relevance import build_search_queries, describe_reason, is_temu_query, reject_reason
from youtube_zh import description_key, translate_videos

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INBOX = os.path.join(ROOT, "inbox")
CST = timezone(timedelta(hours=8))
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

API_BASE = "https://www.googleapis.com/youtube/v3/"
# Actions 的视频步骤限时 7 分钟。给评论、翻译和最终写盘留出时间。
CI_CAPTION_WINDOW = 80
CI_CAPTION_SECONDS = 10


# ---- 字幕抓取（可选依赖：pip install youtube-transcript-api） ----
# 缺库或被 YouTube 拦截时，内容总结自动降级为描述摘录，管道不断。
try:
    from youtube_transcript_api import YouTubeTranscriptApi as _YTTA  # noqa: E402
except Exception:
    _YTTA = None


def log(msg):
    print(msg, flush=True)


def parse_duration(iso):
    """PT12M34S → 秒。"""
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + s


def fmt_duration(sec):
    if sec >= 3600:
        return "%d:%02d:%02d" % (sec // 3600, sec % 3600 // 60, sec % 60)
    return "%d:%02d" % (sec // 60, sec % 60)


# ---------------------------------------------------------------------------
# 字幕全文 → 抽取式内容总结
# 原则：只从字幕里抽取真实说过的句子（带时间戳可回溯核对），不生成、不编造。
# ---------------------------------------------------------------------------
def _clean_caption(text):
    """去 [Music]/[Applause] 之类的标记和空白。"""
    t = (text or "").replace("\n", " ").strip()
    t = re.sub(r"[\[（(【]\s*(music|applause|laughter|音乐|掌声|笑)\s*[\]）)】]", " ", t, flags=re.I)
    t = re.sub(r"^\[.*?\]\s*", "", t).strip()
    return t


def _fetch_transcript_ytta(video_id):
    """youtube-transcript-api 直连。返回 [(start秒, 文本), ...]；失败返回 []。
    注：GitHub Actions 的数据中心 IP 常被 YouTube 拦截（本地家宽通常没问题）。"""
    if _YTTA is None:
        return []
    segs = []
    try:
        if hasattr(_YTTA, "list"):                      # v1.x：实例 API
            api = _YTTA()
            try:
                tr_list = list(api.list(video_id))
                # 优先手工字幕（更准确），否则用第一个（多为自动生成）
                tr = next((t for t in tr_list if not getattr(t, "is_generated", True)),
                          tr_list[0] if tr_list else None)
                if tr is None:
                    return []
                fetched = tr.fetch()
            except Exception:
                fetched = api.fetch(video_id)
            for s in fetched:
                segs.append((float(getattr(s, "start", 0.0) or 0.0),
                             getattr(s, "text", "") or ""))
        else:                                           # 旧版 0.x：静态方法
            for s in _YTTA.get_transcript(video_id):
                segs.append((float(s.get("start", 0.0) or 0.0),
                             s.get("text", "") or ""))
    except Exception as ex:
        log("        · [字幕] 直连失败（%s），尝试 Invidious 镜像…" % type(ex).__name__)
        return []
    cleaned = []
    for st, tx in segs:
        tx = _clean_caption(tx)
        if tx:
            cleaned.append((st, tx))
    return cleaned


# Invidious 公共镜像：直连被拦时的第二数据源。实例随时可能挂，轮询到能用为止。
INVIDIOUS_INSTANCES = [
    "https://inv.nadeko.net",
    "https://invidious.nerdvpn.de",
    "https://yewtu.be",
    "https://iv.melmac.space",
    "https://invidious.f5.si",
]


def _parse_webvtt(raw):
    """WebVTT → [(start秒, 文本), ...]。"""
    segs = []
    cur_start = None
    for line in raw.splitlines():
        line = line.strip()
        m = re.match(r"(\d{1,2}):(\d{2}):(\d{2})[.,]\d{3}\s*-->", line)
        if m:
            cur_start = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
            continue
        if not line or line.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")) or "-->" in line:
            continue
        tx = _clean_caption(re.sub(r"<[^>]+>", "", line))
        if tx and cur_start is not None:
            segs.append((float(cur_start), tx))
    return segs


def _fetch_transcript_invidious(video_id):
    for base in INVIDIOUS_INSTANCES:
        try:
            req = urllib.request.Request(
                base + "/api/v1/captions/" + video_id,
                headers={"User-Agent": UA, "Accept": "application/json"})
            data = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
            caps = data.get("captions") or []
            if not caps:
                continue
            # 优先手工字幕（label 不含 auto-generated）
            caps.sort(key=lambda c: 1 if "auto" in (c.get("label") or "").lower() else 0)
            url = caps[0].get("url") or ""
            if url.startswith("/"):
                url = base + url
            raw = urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": UA}),
                timeout=15).read().decode("utf-8", "ignore")
            segs = _parse_webvtt(raw)
            if segs:
                return segs
        except Exception:
            continue          # 实例挂了/超时，换下一个
    return []


def _fetch_transcript_ytdlp(video_id):
    """yt-dlp 用 ios/android client 抓字幕（与 watch 页面不同风控面）。
    未安装 yt-dlp 或失败返回 []。产物是 WebVTT 文件。"""
    if shutil.which("yt-dlp") is None:
        return []
    import glob
    tmpd = tempfile.mkdtemp(prefix="ytsub-")
    try:
        r = subprocess.run(
            ["yt-dlp", "--skip-download", "--write-subs", "--write-auto-subs",
             "--sub-langs", ".*", "--sub-format", "vtt/best",
             "--extractor-args", "youtube:player_client=ios,android",
             "--no-warnings", "--quiet",
             "-o", os.path.join(tmpd, "%(id)s"),
             "https://www.youtube.com/watch?v=" + video_id],
            capture_output=True, timeout=60)
        vtts = glob.glob(os.path.join(tmpd, "*.vtt"))
        if not vtts:
            return []
        # 优先非 auto（手工）字幕：文件名带 .lang.vtt，手工的排在前面即可（按文件大小，手工一般更大更完整）
        vtts.sort(key=lambda p: (1 if ".auto." in os.path.basename(p) or os.path.basename(p).count(".") > 2 else 0,
                                 -os.path.getsize(p)))
        for p in vtts:
            segs = _parse_webvtt(open(p, encoding="utf-8", errors="ignore").read())
            if segs:
                return segs
        return []
    except Exception:
        return []
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)


def _fetch_transcript_segs(video_id):
    """抓字幕原文段：直连 → Invidious 镜像 → yt-dlp(ios/android client)，
    全失败返回 []（调用方降级为描述摘录）。"""
    segs = _fetch_transcript_ytta(video_id)
    if segs:
        return segs
    segs = _fetch_transcript_invidious(video_id)
    if segs:
        return segs
    segs = _fetch_transcript_ytdlp(video_id)
    if not segs:
        log("        · [字幕] 三条路都没拿到，该视频降级为描述摘录")
    return segs


def _caption_segments(video_id, deadline=None):
    """本地沿用完整链路。Actions 中单独运行字幕抓取，超时后继续处理简介。"""
    if deadline is None:
        return _fetch_transcript_segs(video_id)
    seconds = min(CI_CAPTION_SECONDS, deadline - time.monotonic())
    if seconds <= 0:
        log("        · [字幕] 本轮时间已用完，使用视频简介")
        return []
    command = [sys.executable, os.path.abspath(__file__), "--caption-worker=" + video_id]
    env = os.environ.copy()
    env.pop("YOUTUBE_API_KEY", None)  # 字幕流程不需要 Data API 的密钥。
    try:
        # 单独的进程组可连同字幕工具一起停止，不影响正在合并的其他数据。
        with tempfile.TemporaryDirectory(prefix="yt-captions-") as scratch, \
                subprocess.Popen(command, env={**env, "TMPDIR": scratch}, start_new_session=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as worker:
            try:
                output, _ = worker.communicate(timeout=seconds)
            except subprocess.TimeoutExpired:
                if os.name == "posix":
                    with contextlib.suppress(ProcessLookupError):
                        os.killpg(worker.pid, signal.SIGKILL)
                else:
                    worker.kill()
                worker.wait()
                log("        · [字幕] 超时，使用视频简介")
                return []
            if not worker.returncode:
                rows = json.loads(output)
                if isinstance(rows, list) and all(
                        isinstance(r, list) and len(r) == 2 and isinstance(r[0], (int, float))
                        and isinstance(r[1], str) for r in rows):
                    return rows
    except (OSError, ValueError):
        pass
    log("        · [字幕] 暂不可用，使用视频简介")
    return []


def _info_density(text):
    """实词密度：拉丁词/汉字越多越有信息量。"""
    words = re.findall(r"[A-Za-z\u00c0-\u024f\u0400-\u04ff\u4e00-\u9fff]+", text)
    return sum(len(w) for w in words)


def summarize_transcript(segs, max_points=5):
    """字幕全文 → 抽取式摘要：全程均分 N 个时间窗，每窗选信息密度最高的一句。
    返回 [{t: "mm:ss", s: 句子}, ...]（s 为字幕原文，由调用方翻译）。"""
    if not segs:
        return []
    # 合并成句单元：累积到 ~150 字符或遇到句末标点
    units = []
    buf, buf_start = "", None
    for st, tx in segs:
        if buf_start is None:
            buf_start = st
        buf = (buf + " " + tx).strip()
        if len(buf) >= 150 or (tx and tx[-1] in ".!?。！？"):
            if buf:
                units.append({"start": buf_start, "text": buf})
            buf, buf_start = "", None
    if buf:
        units.append({"start": buf_start, "text": buf})
    units = [u for u in units if len(u["text"]) >= 30]
    if not units:
        return []

    if len(units) <= max_points:
        picked = units
    else:
        span = len(units) / max_points
        picked = []
        for i in range(max_points):
            lo = int(i * span)
            hi = max(int((i + 1) * span), lo + 1)
            window = units[lo:hi]
            if window:
                picked.append(max(window, key=lambda u: _info_density(u["text"])))

    out = []
    for u in picked:
        sec = int(u["start"] or 0)
        out.append({"t": "%d:%02d" % (sec // 60, sec % 60),
                    "s": u["text"][:220].rstrip() + ("…" if len(u["text"]) > 220 else "")})
    return out


def build_transcript_summary(video_id, max_points=5):
    """抓字幕并生成抽取式摘要；失败返回 []（调用方降级为描述摘录）。"""
    return summarize_transcript(_fetch_transcript_segs(video_id), max_points=max_points)


# ---------------------------------------------------------------------------
# YouTube Data API v3
# ---------------------------------------------------------------------------
def api_get(path, params, key, timeout=25):
    if os.getenv("GITHUB_ACTIONS") == "true":
        timeout = min(timeout, 10)
    params = dict(params)
    params["key"] = key
    url = API_BASE + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_video_ids(key, hours, per_search=50, query="Temu"):
    """按主题构造多路检索（Temu 走购物+电商精准词并排除恶搞词；其他主题保持原词两路搜索）。"""
    after = (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids = []
    for q, order in build_search_queries(query):
        try:
            data = api_get("search", {
                "part": "snippet", "q": q, "type": "video",
                "order": order, "publishedAfter": after,
                "maxResults": per_search,
            }, key)
            for it in data.get("items", []):
                vid = (it.get("id") or {}).get("videoId")
                if vid and vid not in ids:
                    ids.append(vid)
        except Exception as ex:
            log("[SKIP] 搜索失败（order=%s）：%s" % (order, ex))
        time.sleep(0.4)
    return ids


def filter_candidates(details, *, min_duration=60, query="Temu"):
    """按时长与主题相关性/反恶搞规则筛选候选视频，返回 (保留列表, 拒收原因计数)。"""
    cands = []
    dropped = {}
    temu_mode = is_temu_query(query)
    q_lower = str(query or "").strip().lower()
    for vid, d in details.items():
        dur = parse_duration((d.get("contentDetails") or {}).get("duration"))
        if dur < min_duration:
            dropped["short-duration"] = dropped.get("short-duration", 0) + 1
            continue
        if temu_mode:
            reason = reject_reason(d, query=query)
            if reason:
                dropped[reason] = dropped.get(reason, 0) + 1
                continue
        else:
            sn = d.get("snippet") or {}
            title = sn.get("title") or ""
            descr = sn.get("description") or ""
            if q_lower and q_lower not in (title + " " + descr).lower():
                dropped["off-topic"] = dropped.get("off-topic", 0) + 1
                continue
        cands.append(dict(d, videoId=vid, _dur=dur))
    return cands, dropped


def fetch_video_details(ids, key):
    """批量拉详情，返回 {videoId: {...}}。"""
    out = {}
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        try:
            data = api_get("videos", {
                "part": "snippet,statistics,contentDetails",
                "id": ",".join(chunk),
            }, key)
        except Exception as ex:
            log("[SKIP] 详情拉取失败：%s" % ex)
            continue
        for it in data.get("items", []):
            out[it["id"]] = {
                "snippet": it.get("snippet") or {},
                "statistics": it.get("statistics") or {},
                "contentDetails": it.get("contentDetails") or {},
            }
        time.sleep(0.3)
    return out


def fetch_comments(video_id, key, max_n=200, channel_id=""):
    """拉取热门评论（relevance 前 max_n 条）及回复，保留作者哈希与创作者标记；失败返回空列表。"""
    comments = []
    token = None
    pages = 0
    while len(comments) < max_n and pages < 2:
        params = {"part": "snippet,replies", "videoId": video_id, "maxResults": 100,
                  "order": "relevance", "textFormat": "plainText"}
        if token:
            params["pageToken"] = token
        try:
            data = api_get("commentThreads", params, key, timeout=12)
        except Exception:
            break
        pages += 1
        for it in data.get("items", []):
            sn = (((it.get("snippet") or {}).get("topLevelComment") or {}).get("snippet") or {})
            text = re.sub(r"https?://\S+", "", (sn.get("textDisplay") or "")).strip()
            if text:
                cid = (sn.get("authorChannelId") or {}).get("value", "")
                row = {"text": text, "orig": text, "likes": int(sn.get("likeCount") or 0),
                       "authorKey": author_key(cid)}
                if channel_id and cid == channel_id:
                    row["creator"] = True
                comments.append(row)
            for r in ((it.get("replies") or {}).get("comments") or []):
                rsn = (r.get("snippet") or {})
                rt = re.sub(r"https?://\S+", "", (rsn.get("textDisplay") or "")).strip()
                if rt:
                    rcid = (rsn.get("authorChannelId") or {}).get("value", "")
                    row = {"text": rt, "orig": rt, "likes": int(rsn.get("likeCount") or 0),
                           "isReply": True, "authorKey": author_key(rcid)}
                    if channel_id and rcid == channel_id:
                        row["creator"] = True
                    comments.append(row)
            if len(comments) >= max_n:
                break
        token = data.get("nextPageToken")
        if not token:
            break
    return comments


def extract_chapters(desc, max_n=12):
    """从简介里抽作者标注的章节（00:00 名称）。"""
    out = []
    seen = set()
    for m in re.finditer(r"(?:^|\n)\s*((?:\d{1,2}:)?\d{1,2}:\d{2})\s+[-–—~|]?\s*(.{2,60}?)\s*$",
                         desc or "", re.M):
        ts, name = m.group(1), m.group(2).strip()
        if ts in seen or re.fullmatch(r"[\W\s]+", name):
            continue
        seen.add(ts)
        out.append({"t": ts, "s": name})
        if len(out) >= max_n:
            break
    return out


def summarize_video(v, key, *, caption_deadline=None):
    """单个视频的规则式整理：优先字幕，其次有效简介，评论按主题与倾向出草稿。
    不做付费或外部大模型调用；生成结果标注依据与覆盖，人工整理后可被合并保护。"""
    sn = v["snippet"]
    stats = v["statistics"]
    desc = sn.get("description") or ""

    log("        · 抓字幕做内容总结…")
    transcript_segs = _caption_segments(v["videoId"], caption_deadline)
    summary_points = summarize_transcript(transcript_segs)
    transcript_text = ""
    timeline = []
    sections = []
    if summary_points:
        intro, _ = brief_from_transcript(summary_points)
        sections = [{"label": "过程与细节", "text": " ".join(p["s"] for p in summary_points)}]
        timeline = [{"t": p["t"], "s": p["s"]} for p in summary_points]
        basis, basis_text = "transcript", "依据：字幕片段与摘要（非逐字稿）"
        coverage = "未核实全片画面与音频"
        brief_source = "transcript"
        transcript_text = " ".join(tx for _, tx in transcript_segs)[:8000]
    else:
        parts = clean_description(desc, limit=5)
        intro = parts[0] if parts else ""
        if len(parts) > 1:
            sections = [{"label": "过程与细节", "text": " ".join(parts[1:])}]
        timeline = extract_chapters(desc)
        basis = "description" if parts else "metadata"
        basis_text = "依据：视频简介与作者章节（未取得字幕）" if timeline else (
            "依据：视频简介原文（未取得字幕）" if parts else "依据：标题与元数据（未取得字幕与有效简介）")
        coverage = "平台简介原文" + ("及作者在简介中标注的章节" if timeline else "") + "；未核实全片画面与音频"
        brief_source = "description" if parts else "metadata"

    channel_id = sn.get("channelId") or ""
    comments = fetch_comments(v["videoId"], key, channel_id=channel_id)
    ranked = rank_comments(comments, limit=200)
    total_comments = int(stats.get("commentCount") or 0)
    reactions = max(0, len(comments) - len(ranked))
    discussion = build_discussion(comments)
    tendency = build_tendency(ranked, total_comments=total_comments, fetched=len(comments), reactions=reactions)
    cstats = comment_stats(ranked, total=total_comments, fetched=len(comments), reactions=reactions)

    return {
        "videoId": v["videoId"],
        "title": (sn.get("title") or "").strip(),
        "channel": (sn.get("channelTitle") or "").strip(),
        "publishedAt": (sn.get("publishedAt") or "")[:10],
        "durationSec": parse_duration(v["contentDetails"].get("duration")),
        "views": int(stats.get("viewCount") or 0),
        "likes": int(stats.get("likeCount") or 0),
        "commentCount": total_comments,
        "intro": intro,
        "briefSource": brief_source,
        "summary": {"basis": basis, "basisText": basis_text, "coverage": coverage,
                     "sections": sections, "timeline": timeline,
                     "chapters": extract_chapters(desc) if basis == "transcript" else []},
        "discussion": discussion,
        "tendency": tendency,
        "comments": ranked,
        "commentStats": cstats,
        "briefAuto": True,
        "transcriptText": transcript_text,
    }


def load_api_key():
    """key 来源：环境变量 YOUTUBE_API_KEY > 项目根 .env.local（不进 git，本地跑用）。"""
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if key:
        return key
    env_file = os.path.join(ROOT, ".env.local")
    if os.path.isfile(env_file):
        try:
            for line in open(env_file, encoding="utf-8"):
                line = line.strip()
                if line.startswith("YOUTUBE_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
        except Exception:
            pass
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", default="Temu", help="搜索关键词（默认 Temu）")
    ap.add_argument("--hours", type=int, default=48, help="搜索时间窗（小时）")
    ap.add_argument("--max", type=int, default=8, help="最多保留多少个视频")
    ap.add_argument("--min-duration", type=int, default=60, help="过滤短于 N 秒的视频")
    ap.add_argument("--no-update", action="store_true", help="只生成 JSON，不更新页面")
    ap.add_argument("--no-translate", action="store_true", help="跳过中文翻译")
    ap.add_argument("--print", dest="do_print", action="store_true", help="打印结果 JSON")
    ap.add_argument("--caption-worker", help=argparse.SUPPRESS)
    args = ap.parse_args()

    if args.caption_worker is not None:
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", args.caption_worker):
            ap.error("视频编号格式异常")
        with contextlib.redirect_stdout(sys.stderr):
            rows = _fetch_transcript_segs(args.caption_worker)
        print(json.dumps(rows, allow_nan=False))
        return

    key = load_api_key()
    if not key:
        log("[SKIP] 未配置 YOUTUBE_API_KEY（环境变量或项目根 .env.local），本次跳过")
        return

    now = datetime.now(CST)
    log("    [1/5] 搜索过去 %d 小时的 %s 视频…" % (args.hours, args.query))
    ids = search_video_ids(key, args.hours, query=args.query)
    if not ids:
        log("[FAIL] YouTube 搜索没有返回任何结果（API 配额或网络问题？）")
        sys.exit(1)
    log("        搜到 %d 个候选" % len(ids))

    log("    [2/5] 拉取视频详情…")
    details = fetch_video_details(ids, key)
    cands, dropped = filter_candidates(details, min_duration=args.min_duration, query=args.query)
    if dropped:
        summary = "、".join(
            "%s %d" % (describe_reason(k) if k != "short-duration" else "时长过短", v)
            for k, v in sorted(dropped.items(), key=lambda kv: -kv[1])
        )
        log("        过滤掉 %d 个无关/恶搞或过短候选（%s）" % (sum(dropped.values()), summary))
    cands.sort(key=lambda v: -int(v["statistics"].get("viewCount") or 0))
    cands = cands[:args.max]
    if not cands:
        log("[FAIL] 时间窗内没有符合条件的 %s 视频，页面保持原样" % args.query)
        sys.exit(1)
    log("        选取 %d 个（按播放量）" % len(cands))

    log("    [3/5] 抓取热门评论并做情绪/主题统计…")
    videos = []
    caption_deadline = (time.monotonic() + CI_CAPTION_WINDOW
                        if os.getenv("GITHUB_ACTIONS") == "true" else None)
    for i, v in enumerate(cands, 1):
        log("        (%d/%d) %s" % (i, len(cands), v["snippet"].get("title", "")[:60]))
        videos.append(summarize_video(v, key, caption_deadline=caption_deadline))
        time.sleep(0.3)

    for v in videos:
        v["titleOriginal"] = v["title"]
        if v.get("intro"):
            v["descriptionKey"] = description_key(v["intro"])
    if not args.no_translate:
        log("    [4/5] 翻译成中文…")
        translate_videos(videos)
    else:
        log("    [4/5] 已按 --no-translate 跳过本次抓取翻译")

    out = {"updatedAt": now.strftime("%Y-%m-%dT%H:%M"), "query": args.query, "videos": videos}
    os.makedirs(INBOX, exist_ok=True)
    path = os.path.join(INBOX, "youtube-%s.json" % now.strftime("%Y-%m-%d"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    log("\n[OK] 已写入 %s（%d 个视频）" % (path, len(videos)))

    if args.do_print:
        print(json.dumps(out, ensure_ascii=False, indent=2))

    if args.no_update:
        return

    command = [sys.executable, os.path.join(HERE, "update_youtube.py"), "--file", path]
    if args.no_translate:
        command.append("--no-translate")
    r = subprocess.run(command, cwd=HERE)
    if r.returncode != 0:
        log("[FAIL] update_youtube.py 执行失败")
        sys.exit(r.returncode)


if __name__ == "__main__":
    main()
