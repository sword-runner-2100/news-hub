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
    - 简介（intro / briefPoints / briefSource）、评论提炼（discussion）与热评
      （topComments）在人工或外部整理后优先级最高，自动抓取的草稿不能覆盖它们。
    - 购物反馈、评级抽样等旧字段不再生成，并在合并时清除。
    - 数据没变化就不改动文件（幂等）
    - 每次改动前自动备份 index.html 到 backups/（保留最近 10 份）
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

from youtube_brief import build_tendency, refresh_comment_stats
from youtube_relevance import describe_reason, is_temu_query, reject_reason
from youtube_zh import chinese, description_key, translate_videos

from page_io import (backup_page, balanced_object, eval_js_object, inline_json, read_block,
                     render_block, save_page, valid_day, valid_minute)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML_PATH = os.path.join(ROOT, "index.html")
BACKUP_DIR = os.path.join(ROOT, "backups")
START_MARK = "/* <<<YOUTUBE_DATA_START>>> */"
END_MARK = "/* <<<YOUTUBE_DATA_END>>> */"
CST = timezone(timedelta(hours=8))
RETAIN_DAYS = 10        # 旧视频保留窗口：首次上榜日算起的自然日数
MAX_VIDEOS = 96         # 页面最多展示的视频数（每天最多 8 个新上榜 × 10 天窗口）

# 整理后的卡片正文、评论与总结字段：按 videoId 保护，自动抓取草稿不覆盖。
BRIEF_FIELDS = ("intro", "summary", "briefSource", "discussion", "tendency",
                "comments", "commentStats", "topComments")
# 已彻底移除的购物反馈 / 评级抽样 / 旧版简版字段。
RETIRED_FIELDS = ("feedback", "sampled", "sentiment", "themes", "commentSummary",
                  "summarySource", "summaryPoints", "aiSummary", "introSource",
                  "chapters", "briefPoints")


def compute_stats(videos):
    """按当前视频列表重算 YOUTUBE_DATA.stats，保证 stats.videos 与数组长度一致。"""
    with_comments = 0
    platform_total = 0
    displayed = 0
    analyzed = 0
    viewers = 0
    replies = 0
    creator_ex = 0
    uncertain_ex = 0
    for v in videos:
        cs = v.get("commentStats") or {}
        comments = v.get("comments") or []
        if comments or cs.get("displayed"):
            with_comments += 1
        platform_total += int(cs.get("total", v.get("commentCount", 0)) or 0)
        displayed += int(cs.get("displayed", len(comments)) or 0)
        analyzed += int(cs.get("analyzedComments", 0) or 0)
        viewers += int(cs.get("analyzedViewers", 0) or 0)
        replies += int(cs.get("replies", 0) or 0)
        creator_ex += int(cs.get("creatorExcluded", 0) or 0)
        uncertain_ex += int(cs.get("uncertainExcluded", 0) or 0)
    return {
        "videos": len(videos),
        "videosWithComments": with_comments,
        "videosWithoutComments": len(videos) - with_comments,
        "platformTotal": platform_total,
        "displayedComments": displayed,
        "analyzedComments": analyzed,
        "analyzedViewers": viewers,
        "replies": replies,
        "creatorExcluded": creator_ex,
        "uncertainExcluded": uncertain_ex,
    }


def _dedupe_title_key(v):
    ch = re.sub(r"\s+", " ", str(v.get("channel") or "").strip().lower())
    title = re.sub(r"\s+", " ", str(v.get("titleOriginal") or v.get("title") or "").strip().lower())
    return (ch, title) if ch and title else None


def _needs_relevance_check(nv, payload_has_query, query):
    """判断该条入库视频是否需要执行主题相关性校验。

    - 显式标注 relevanceReviewed=True 的人工复核豁免条目直接放行；
    - 否则只要 payload 指定了主题、或条目属于自动抓取、或条目文本涉及 Temu，均须校验。
    """
    if nv.get("relevanceReviewed") is True:
        return False
    if not is_temu_query(query):
        return False
    if payload_has_query or nv.get("briefAuto"):
        return True
    probe = " ".join(str(nv.get(k) or "") for k in ("title", "titleOriginal", "intro", "channel"))
    return is_temu_query(probe)


def carry_summary(ov, nv):
    """按 videoId 保护旧卡片。自动草稿（briefAuto）不能覆盖整理过的简介、评论、总结与译文。"""
    for key in ("coverZh", "channelZh"):
        if key in ov and key not in nv:
            nv[key] = ov[key]
    if ov.get("lowRelevance"):
        nv["lowRelevance"] = True
    same_title = ov.get("titleOriginal") and ov["titleOriginal"] == nv.get("titleOriginal")
    if chinese(ov.get("title")) and (
            (same_title and not chinese(nv.get("title")))
            or (not nv.get("titleOriginal") and not chinese(nv.get("title")))):
        nv["title"] = ov["title"]
    curated = bool(ov.get("intro") or ov.get("summary") or ov.get("discussion")
                   or ov.get("comments") or ov.get("tendency"))
    if nv.get("briefAuto"):
        if curated:
            for key in BRIEF_FIELDS:
                if key in ov:
                    nv[key] = ov[key]
                elif key in ("summary", "tendency", "comments", "commentStats"):
                    nv.pop(key, None)
            nv["briefSource"] = ov.get("briefSource") or "curated"
        nv.pop("briefAuto", None)
    return nv


def strip_retired(v):
    for key in RETIRED_FIELDS:
        v.pop(key, None)
    for key in ("comments", "topComments"):
        for c in v.get(key) or []:
            if isinstance(c, dict):
                c.pop("sent", None)
    return v


def die(msg):
    print("[FAIL] " + msg, file=sys.stderr)
    sys.exit(1)


def backup():
    return backup_page(HTML_PATH, BACKUP_DIR)


def _is_points(rows):
    return isinstance(rows, list) and all(
        (isinstance(r, dict) and isinstance(r.get("s"), str) and r["s"].strip())
        or (isinstance(r, str) and r.strip()) for r in rows)


def valid_videos(rows, *, history=False):
    if not isinstance(rows, list):
        return False
    ids = set()
    for row in rows:
        if not isinstance(row, dict):
            return False
        vid = row.get("videoId")
        if not isinstance(vid, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", vid) or vid in ids:
            return False
        ids.add(vid)
        if history and not valid_day(row.get("fetchedAt")):
            return False
        if not isinstance(row.get("exclude", False), bool):
            return False
        if not history and row.get("exclude"):
            continue
        if not isinstance(row.get("title"), str) or not row["title"].strip():
            return False
        if not isinstance(row.get("intro", ""), str):
            return False
        summary = row.get("summary")
        if summary is not None and not (history and isinstance(summary, str)):
            if not isinstance(summary, dict):
                return False
            if not isinstance(summary.get("sections", []), list) or not isinstance(summary.get("timeline", []), list):
                return False
            if not all(isinstance(x, dict) and isinstance(x.get("label"), str) and isinstance(x.get("text"), str)
                       for x in summary.get("sections", [])):
                return False
            if not all(isinstance(x, dict) and isinstance(x.get("t"), str) and isinstance(x.get("s"), str)
                       for x in summary.get("timeline", [])):
                return False
            if not isinstance(summary.get("chapters", []), list) or not all(
                    isinstance(x, dict) and isinstance(x.get("t"), str) and isinstance(x.get("s"), str)
                    for x in summary.get("chapters", [])):
                return False
        for key in ("comments", "topComments"):
            value = row.get(key, [])
            if not isinstance(value, list) or not all(isinstance(r, dict) for r in value):
                return False
            if key == "comments" and not all(isinstance(r.get("text"), str) and r["text"].strip() for r in value):
                return False
        discussion = row.get("discussion", [])
        if not isinstance(discussion, list) or not all(isinstance(r, dict) for r in discussion):
            return False
        for d in discussion:
            if "topic" in d:
                if not isinstance(d.get("topic"), str) or not _is_points(d.get("points", [])):
                    return False
            elif not (isinstance(d.get("s"), str) and d["s"].strip()):
                return False
        tendency = row.get("tendency")
        if tendency is not None:
            if not isinstance(tendency, dict) or tendency.get("label") not in ("正向", "负向", "中性", "分歧", "证据不足"):
                return False
        for key in ("views", "likes", "durationSec", "commentCount"):
            if key in row and (type(row[key]) is not int or row[key] < 0):
                return False
    return True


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

    incoming = payload.get("videos") if isinstance(payload, dict) else None
    if not isinstance(incoming, list) or not incoming:
        die("JSON 里没有 videos 数组")

    if payload.get("updatedAt") and not valid_minute(payload["updatedAt"]):
        die("请使用 YYYY-MM-DDTHH:MM 格式的更新日期")
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    try:
        data, s, e = read_block(html, "YOUTUBE_DATA")
    except ValueError as ex:
        die("YOUTUBE_DATA 解析失败：%s" % ex)

    if not valid_videos(incoming) or not valid_videos(data.get("videos"), history=True):
        die("视频格式异常或编号重复，保留原页面")
    old = {v["videoId"]: v for v in data["videos"]}
    today = datetime.now(CST).strftime("%Y-%m-%d")
    cutoff = (datetime.now(CST) - timedelta(days=RETAIN_DAYS)).strftime("%Y-%m-%d")

    before = json.dumps(data["videos"], sort_keys=True, ensure_ascii=False)
    for nv in incoming:
        if not nv.get("titleOriginal"):
            nv["titleOriginal"] = (old.get(nv.get("videoId"), {}).get("titleOriginal")
                                   if chinese(nv.get("title")) else None) or nv.get("title")
    if not args.no_translate:
        translate_videos([v for v in incoming if not v.get("exclude")], budget=50)

    changed = []
    auto_tendency = set()
    filtered_out = {}
    payload_has_query = "query" in payload
    query = str(payload.get("query") or "Temu").strip() or "Temu"
    for nv in incoming:
        vid = nv.get("videoId")
        was_auto = bool(nv.get("briefAuto"))
        # 排除标记：搜索噪声（如斯拉夫语 "temu" 词形巧合、纯引流标签）直接从页面剔除
        if nv.get("exclude"):
            if old.pop(vid, None) is not None:
                changed.append(vid)
            continue
        ov = old.get(vid)
        if _needs_relevance_check(nv, payload_has_query, query):
            probe = dict(ov or {}, **nv)
            # 若已有非自动整理条目且本身不含 Temu（如离线测试占位数据），仅对含 Temu 或显式 query 校验
            probe_text = " ".join(str(probe.get(k) or "") for k in ("title", "titleOriginal", "intro", "channel"))
            if payload_has_query or is_temu_query(probe_text):
                reason = reject_reason(probe, query=query)
                if reason:
                    filtered_out[reason] = filtered_out.get(reason, 0) + 1
                    if old.pop(vid, None) is not None:
                        changed.append(vid)
                    continue
        nv.pop("transcriptText", None)
        if ov is None:
            # 新上榜视频：以今天作为它的分组日（页面上出现在今天的块里）
            nv["fetchedAt"] = today
            changed.append(vid)
            if was_auto:
                auto_tendency.add(vid)
        else:
            curated_old = bool(ov.get("intro") or ov.get("summary") or ov.get("discussion")
                               or ov.get("comments") or ov.get("tendency"))
            if was_auto and not curated_old:
                auto_tendency.add(vid)
            nv["fetchedAt"] = ov["fetchedAt"] if ov["fetchedAt"] >= cutoff else today
            carry_summary(ov, nv)
            # 离线补写摘要的条目可能只带标题和新摘要，保留未提供的统计信息。
            for key in ("channel", "publishedAt", "durationSec", "views", "likes",
                        "commentCount", "briefSource"):
                if key in ov:
                    nv.setdefault(key, ov[key])
            if ov != nv:
                changed.append(vid)
        old[vid] = strip_retired(nv)

    if filtered_out:
        detail = "、".join("%s %d" % (describe_reason(k), v) for k, v in sorted(filtered_out.items(), key=lambda kv: -kv[1]))
        print("[FILTER] 已拦截 %d 条无关/恶搞新增视频（%s）" % (sum(filtered_out.values()), detail))

    # 纯排除清单不代表成功刷新，不清理其他历史视频。
    refresh = any(not v.get("exclude") for v in incoming) and (bool(changed) or not filtered_out)
    merged = [strip_retired(v) for v in old.values() if not refresh or v["fetchedAt"] >= cutoff]
    merged.sort(key=lambda v: (v.get("fetchedAt") or "", v.get("views") or 0), reverse=True)
    # 同频道同原标题去重：保留更高播放量/更新的条目，防止重发重复卡片
    deduped = []
    seen_title_keys = set()
    for v in merged:
        tk = _dedupe_title_key(v)
        if tk and tk in seen_title_keys:
            continue
        if tk:
            seen_title_keys.add(tk)
        deduped.append(v)
    merged = deduped[:MAX_VIDEOS]

    if not args.no_translate:
        # 也处理没有再次进入搜索结果的历史视频。新条目已在上面重试过。
        fresh = {v.get("videoId") for v in incoming}
        translate_videos([v for v in merged if v["videoId"] not in fresh], budget=35)
    for row in merged:
        refresh_comment_stats(row)
        if row["videoId"] in auto_tendency:
            cs = row.get("commentStats") or {}
            row["tendency"] = build_tendency(row.get("comments") or [],
                                             total_comments=row.get("commentCount", cs.get("total", 0)),
                                             fetched=cs.get("fetched"), reactions=cs.get("reactions", 0))
    if before == json.dumps(merged, sort_keys=True, ensure_ascii=False):
        print("[OK] 没有检测到变化，页面未改动")
        return

    data["videos"] = merged
    if "stats" in data:
        data["stats"] = compute_stats(merged)
    data["updatedAt"] = str(payload.get("updatedAt") or
                            datetime.now(CST).strftime("%Y-%m-%dT%H:%M"))

    new_html = render_block(html, "YOUTUBE_DATA", data, s, e)
    save_page(HTML_PATH, html, new_html, None if args.no_backup else backup)

    print("[OK] YouTube 数据已更新（%s）：%d 个视频在页面上（新增/更新 %d 个）"
          % (data["updatedAt"], len(merged), len(changed)))


if __name__ == "__main__":
    main()
