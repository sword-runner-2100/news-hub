#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日新闻汇总台 —— YouTube 视频数据合并进 index.html

用法：
    python3 update_youtube.py --file inbox/youtube-2026-09-23.json

输入 JSON 格式（由 fetch_youtube.py 产出）：
{
  "updatedAt": "2026-09-23T09:00",
  "videos": [ { "videoId": "...", "title": "...", ... } ]
}

合并策略：
    - 新视频 fetchedAt = 抓取日，页面上出现在当天的分组块里（像新闻时间线按天一块）
    - 在榜视频：数据字段（播放/评论等）持续更新，但保留首次上榜日，分组位置不挪窝
    - 只保留 fetchedAt 在近 RETAIN_DAYS 天内的，最多 MAX_VIDEOS 条
    - 内容总结按来源优先级继承：AI 通读字幕 > 字幕摘句 > 视频描述。
      AI 总结由仓库外的 WorkBuddy 自动化写入 index.html，云端抓取脚本不产出它，
      合并时若被新一轮的 description 覆盖，每次 Actions 刷新都会丢失（历史反复踩坑）。
    - 数据没变化就不改动文件（幂等）
    - 每次改动前自动备份 index.html 到 backups/（保留最近 10 份）
"""

import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timedelta, timezone

from product_feedback import build_feedback
from youtube_zh import chinese, description_key, translate_videos

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML_PATH = os.path.join(ROOT, "index.html")
BACKUP_DIR = os.path.join(ROOT, "backups")
START_MARK = "/* <<<YOUTUBE_DATA_START>>> */"
END_MARK = "/* <<<YOUTUBE_DATA_END>>> */"
CST = timezone(timedelta(hours=8))
RETAIN_DAYS = 10        # 旧视频保留窗口：首次上榜日算起的自然日数
MAX_VIDEOS = 96         # 页面最多展示的视频数（每天最多 8 个新上榜 × 10 天窗口）

# 内容总结的来源优先级。aiSummary 由仓库外自动化注入，云端脚本永远抓不到，
# 因此它必须是最高优先级，且不能被任何低级来源覆盖。
SUMMARY_FIELDS = ("aiSummary", "summary", "summarySource", "summaryPoints", "descriptionKey")


def summary_rank(v):
    """先保住可读的中文，再比较来源。空简介不能覆盖已有内容。"""
    if not v:
        return (False, 0)
    text = v.get("aiSummary") or (v.get("summary") if v.get("summarySource") == "ai" else "")
    if text:
        return (chinese(text), 3)
    points = v.get("summaryPoints") or []
    if points:
        return (all(chinese(p.get("s")) for p in points), 2)
    if v.get("summary"):
        return (chinese(v["summary"]), 1)
    return (False, 0)


def carry_summary(ov, nv):
    """按 videoId 保护旧译文。不同视频、不同评论间不复用译文。"""
    # 封面标注、中文频道名和核对过的热评均绑定同一条视频。
    for key in ("coverZh", "channelZh"):
        if key in ov and key not in nv:
            nv[key] = ov[key]
    if (ov.get("feedback") or {}).get("reviewed") and not (nv.get("feedback") or {}).get("reviewed"):
        nv["feedback"] = ov["feedback"]
        nv["topComments"] = ov.get("topComments") or []
    if ov.get("lowRelevance"):
        nv["lowRelevance"] = True
    same_title = ov.get("titleOriginal") and ov["titleOriginal"] == nv.get("titleOriginal")
    if chinese(ov.get("title")) and (
            (same_title and (not nv.get("aiSummary") or not chinese(nv.get("title"))))
            or (not nv.get("titleOriginal") and not chinese(nv.get("title")))):
        nv["title"] = ov["title"]
    if same_title and (ov.get("feedback") or {}).get("reviewed"):
        nv["title"] = ov["title"]
        if ov.get("chapters") and not all(chinese(c.get("name")) for c in nv.get("chapters",[]) or [{}]):
            nv["chapters"] = ov["chapters"]
    same_description = (ov.get("descriptionKey") and ov["descriptionKey"] == nv.get("descriptionKey")
                        and ov.get("summarySource") == nv.get("summarySource") == "description"
                        and chinese(ov.get("summary")) and not nv.get("aiSummary"))
    if (same_title and summary_rank(ov) >= summary_rank(nv)
            and (same_description or not nv.get("summary") or not chinese(nv["summary"]) or summary_rank(ov)>summary_rank(nv))):
        for key in ("intro", "introSource"):
            if key in ov:
                nv.setdefault(key, ov[key])
    if same_description or summary_rank(ov) > summary_rank(nv):
        for key in SUMMARY_FIELDS:
            if key in ov:
                nv[key] = ov[key]
            else:
                nv.pop(key, None)


def inline_json(data):
    # 网页直接内联 JSON，来自标题、字幕和热评的标签只能是字符串。
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def die(msg):
    print("[FAIL] " + msg, file=sys.stderr)
    sys.exit(1)


def backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now(CST).strftime("%Y%m%d-%H%M%S")
    dst = os.path.join(BACKUP_DIR, "index-%s.html" % stamp)
    shutil.copy2(HTML_PATH, dst)
    olds = sorted([f for f in os.listdir(BACKUP_DIR) if f.startswith("index-") and f.endswith(".html")])
    for f in olds[:-10]:
        try:
            os.remove(os.path.join(BACKUP_DIR, f))
        except OSError:
            pass
    return dst


def balanced_object(src, name):
    """从 JS 源码里按花括号配平取出 `const name = {...}` 的对象字面量，返回 (start, end)。"""
    p = src.find(name)
    if p < 0:
        die("找不到 %s" % name)
    i = src.find("{", p)
    if i < 0:
        die("%s 后面没有找到 {" % name)
    depth = 0
    quote, escaped = "", False
    for k in range(i, len(src)):
        if quote:
            if escaped:
                escaped = False
            elif src[k] == "\\":
                escaped = True
            elif src[k] == quote:
                quote = ""
        elif src[k] in ("'", '"'):
            quote = src[k]
        elif src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                return i, k + 1
    die("%s 的花括号不配平" % name)


def eval_js_object(lit):
    """把 JS 对象字面量（键未加引号）安全地转成 Python 对象。"""
    return json.loads(_quote_keys(lit))


def _quote_keys(lit):
    out = []
    n = len(lit)
    k = 0
    in_str = False
    quote = ""
    while k < n:
        ch = lit[k]
        if in_str:
            out.append(ch)
            if ch == "\\" and k + 1 < n:
                out.append(ch_next(lit, k))
                k += 2
                continue
            if ch == quote:
                in_str = False
            k += 1
            continue
        if ch in ('"', "'"):
            in_str = True
            quote = ch
            out.append(ch)
            k += 1
            continue
        if ch.isalpha() or ch == "_":
            m = k
            while m < n and (lit[m].isalnum() or lit[m] in "_"):
                m += 1
            word = lit[k:m]
            p = m
            while p < n and lit[p] in " \t\r\n":
                p += 1
            if p < n and lit[p] == ":":
                out.append('"%s"' % word)
            else:
                out.append(word)
            k = m
            continue
        out.append(ch)
        k += 1
    return "".join(out)


def ch_next(lit, k):
    return lit[k + 1] if k + 1 < len(lit) else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="待导入的 YouTube 数据 JSON 路径")
    ap.add_argument("--no-backup", action="store_true", help="不做备份")
    ap.add_argument("--no-translate", action="store_true", help="离线合并，仍保留旧中文")
    args = ap.parse_args()

    src = args.file if os.path.isabs(args.file) else os.path.join(os.getcwd(), args.file)
    if not os.path.isfile(src):
        die("找不到输入文件：%s" % src)
    try:
        with open(src, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except Exception as ex:
        die("输入文件解析失败：%s" % ex)

    incoming = payload.get("videos")
    if not isinstance(incoming, list) or not incoming:
        die("JSON 里没有 videos 数组")

    with open(HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    s = html.find(START_MARK)
    e = html.find(END_MARK)
    if s < 0 or e < 0:
        die("index.html 里找不到 YOUTUBE_DATA 标记")

    block = html[s + len(START_MARK):e]
    i, j = balanced_object(block, "YOUTUBE_DATA")
    try:
        data = eval_js_object(block[i:j])
    except Exception as ex:
        die("YOUTUBE_DATA 解析失败：%s" % ex)

    old = {v.get("videoId"): v for v in data.get("videos", []) if v.get("videoId")}
    today = datetime.now(CST).strftime("%Y-%m-%d")
    cutoff = (datetime.now(CST) - timedelta(days=RETAIN_DAYS)).strftime("%Y-%m-%d")

    # 对比原始快照，历史条目补译后也必须写回。按旧中文优先选择前，
    # 先给仅在本机生成原文的抓取结果一次翻译机会。
    before = json.dumps(data["videos"], sort_keys=True, ensure_ascii=False)
    for nv in incoming:
        if nv.get("summarySource") == "description" and nv.get("summary") and not chinese(nv["summary"]):
            nv["descriptionKey"] = description_key(nv["summary"])
        if not nv.get("titleOriginal"):
            nv["titleOriginal"] = (old.get(nv.get("videoId"), {}).get("titleOriginal")
                                   if chinese(nv.get("title")) else None) or nv.get("title")
    if not args.no_translate:
        translate_videos([v for v in incoming if not v.get("exclude")], budget=50)

    changed = []
    for nv in incoming:
        vid = nv.get("videoId")
        if not vid:
            continue
        # 排除标记：搜索噪声（如斯拉夫语 "temu" 词形巧合、纯引流标签）直接从页面剔除
        if nv.get("exclude"):
            if old.pop(vid, None) is not None:
                changed.append(vid)
            continue
        # 字幕全文是给 AI 总结用的原料，不进页面
        nv.pop("transcriptText", None)
        ov = old.get(vid)
        if ov is None:
            # 新上榜视频：以今天作为它的分组日（页面上出现在今天的块里）
            nv["fetchedAt"] = today
            changed.append(vid)
        else:
            # 在榜视频：数据字段取最新，但保留首次上榜日，页面上不挪窝
            nv["fetchedAt"] = ov.get("fetchedAt") or today
            # AI 通读字幕的总结 > 字幕摘句 > 视频描述。高级总结只在
            # 仓库外由 WorkBuddy 自动化产出，云端每轮抓取拿不到，必须继承，
            # 否则每次 Actions 刷新都会把 AI 总结降级回 description。
            carry_summary(ov, nv)
            if ov != nv:
                changed.append(vid)
        old[vid] = nv

    # 只保留近期抓到的视频，控制页面体积
    merged = [v for v in old.values() if (v.get("fetchedAt") or "") >= cutoff]
    merged.sort(key=lambda v: (v.get("fetchedAt") or "", v.get("views") or 0), reverse=True)
    merged = merged[:MAX_VIDEOS]

    if not args.no_translate:
        # 也处理没有再次进入搜索结果的历史视频。新条目已在上面重试过。
        fresh = {v.get("videoId") for v in incoming}
        translate_videos([v for v in merged if v["videoId"] not in fresh], budget=35)
    for row in merged:
        if not (row.get("feedback") or {}).get("reviewed"):
            row["feedback"] = build_feedback(row.get("topComments"))
    if before == json.dumps(merged, sort_keys=True, ensure_ascii=False):
        print("[OK] 没有检测到变化，页面未改动")
        return

    data["videos"] = merged
    data["updatedAt"] = str(payload.get("updatedAt") or
                            datetime.now(CST).strftime("%Y-%m-%dT%H:%M"))

    if not args.no_backup:
        backup()

    body = inline_json(data)
    new_block = (START_MARK + "\nconst YOUTUBE_DATA = " + body + ";\n" + END_MARK)
    new_html = html[:s] + new_block + html[e + len(END_MARK):]
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(new_html)

    print("[OK] YouTube 数据已更新（%s）：%d 个视频在页面上（新增/更新 %d 个）"
          % (data["updatedAt"], len(merged), len(changed)))


if __name__ == "__main__":
    main()
