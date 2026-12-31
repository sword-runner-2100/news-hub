#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日新闻汇总台 —— 数据更新脚本

用法：
    python3 update_news.py --file inbox/2026-08-30.json
    python3 update_news.py --file inbox/2026-08-30.json --keep-days 180

输入 JSON 支持两种格式：
    1) {"date":"2026-08-30","items":[{...},{...}]}
    2) [{...},{...}]                       # 数组形式，date 缺省取今天

单条 item 字段：
    topic    必填  ubisoft | temu
    title    必填  标题
    summary  选填  摘要（1-3 句）
    source   选填  来源媒体名
    url      选填  原文链接（同时作为去重键）
    pubDate  选填  原文发布时间 YYYY-MM-DD
    cat      选填  分类短标签，如 财报 / 监管 / 战略 / 产品
    date     选填  抓取日期 YYYY-MM-DD，缺省取当天

行为：
    - 合并进 index.html 的 SEED_DATA 区块，最新一天置顶
    - 按 url（无 url 则按 title+topic）去重，已存在的不重复写入
    - 自动清理超过 --keep-days 天的历史（默认 180 天，0 表示不清理）
    - 每次改动前自动备份 index.html 到 backups/（保留最近 10 份）
    - 仅在数据确实变化时更新 DATA_VERSION 为当前时间戳；无变化不写文件（幂等）
    - inbox/added.json 按「同一抓取日累加、跨天重置」维护，供微信早报读取
"""

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dedupe_lib import SimilarIndex   # noqa: E402
from news_quality import quality_reason, describe_reason   # noqa: E402
from page_io import atomic_write, backup_page, read_seed, render_block, save_page, valid_day

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML_PATH = os.path.join(ROOT, "index.html")
BACKUP_DIR = os.path.join(ROOT, "backups")
START_MARK = "/* <<<SEED_DATA_START>>> */"
END_MARK = "/* <<<SEED_DATA_END>>> */"
VALID_TOPICS = ("ubisoft", "temu")
CST = timezone(timedelta(hours=8))


def die(msg):
    print("[FAIL] " + msg, file=sys.stderr)
    sys.exit(1)


def today():
    return datetime.now(CST).strftime("%Y-%m-%d")


def slugify(text, maxlen=60):
    s = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", str(text or "")).strip("-").lower()
    return (s[:maxlen] or "item")


def normalize(item, fallback_date):
    if not isinstance(item, dict) or not isinstance(item.get("title"), str):
        return None
    day = item.get("date") or fallback_date or today()
    if not valid_day(day):
        return None
    title = item["title"].strip()
    topic = str(item.get("topic") or "").strip().lower()
    if not title:
        return None
    if topic not in VALID_TOPICS:
        return None
    url = str(item.get("url") or "").strip()
    if url:
        try:
            parts = urlsplit(url)
            if parts.scheme not in ("http", "https") or not parts.hostname:
                return None
        except ValueError:
            return None
    ident = str(item.get("id") or "").strip()
    if not ident:
        key = url if url else (topic + "|" + title)
        # Bing News 的 apiclick 链接前 60 字符完全相同，slugify 截断后不同新闻会
        # 撞成同一个 id（历史数据里已有 4 组、9 条）。追加完整 key 的短哈希保证唯一。
        # 已有条目靠 url 去重，不会因规则变化被重复入库，历史 id 保持不变。
        digest = hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]
        ident = (topic + "-" + re.sub(r"[^0-9a-zA-Z]", "", (fallback_date or ""))
                 + "-" + slugify(key) + "-" + digest)
    pub = str(item.get("pubDate") or "").strip()
    if pub:
        m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", pub)
        pub = m.group(0) if m and valid_day(m.group(0)) else ""
    return {
        "id": ident,
        "date": day,
        "topic": topic,
        "cat": str(item.get("cat") or "").strip()[:12],
        "title": title[:200],
        "summary": str(item.get("summary") or "").strip()[:600],
        "source": str(item.get("source") or "").strip()[:60],
        "url": url,
        "pubDate": pub,
    }


def backup():
    return backup_page(HTML_PATH, BACKUP_DIR)


def save_added(fetch_date, added_items):
    # 把本次真正新增的条目单独存一份，供 push_wechat.py 使用 ——
    # 否则推送脚本得自己去比对新旧全量数据才能知道该发哪几条。
    # 同一次 workflow 里 update_news.py 会被调多次（新闻 → LinkedIn）。
    # 以前每次都全量覆盖 added.json，后一步会把前一步的新增抹掉，早报漏发；
    # 完全不写又会残留上一轮的文件，早报重发旧条目。改成同日累加、跨天重置。
    inbox_dir = os.path.join(ROOT, "inbox")
    os.makedirs(inbox_dir, exist_ok=True)
    added_path = os.path.join(inbox_dir, "added.json")
    carried, prev = [], None
    try:
        with open(added_path, "r", encoding="utf-8") as f:
            prev = json.load(f)
        if (isinstance(prev, dict) and prev.get("date") == fetch_date
                and isinstance(prev.get("items"), list)):
            carried = [i for i in prev["items"] if isinstance(i, dict)]
    except (OSError, ValueError):
        carried = []
    seen, combined = set(), []
    for it in carried + added_items:
        k = (it.get("url") or "") or (it.get("id") or "") or (it.get("title") or "")
        if not isinstance(k, str) or not k or k in seen:
            continue
        seen.add(k)
        combined.append(it)
    current = {"date": fetch_date, "items": combined}
    if current != prev:
        atomic_write(added_path, json.dumps(current, ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="待导入的新闻 JSON 文件路径")
    ap.add_argument("--keep-days", type=int, default=180, help="保留最近 N 天，0 表示不清理")
    ap.add_argument("--no-backup", action="store_true", help="不做备份")
    args = ap.parse_args()

    src = args.file if os.path.isabs(args.file) else os.path.join(os.getcwd(), args.file)
    if not os.path.isfile(src):
        die("找不到输入文件：%s" % src)

    try:
        with open(src, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except Exception as ex:
        die("输入文件解析失败：%s" % ex)

    if isinstance(payload, dict):
        fetch_date = str(payload.get("date") or today()).strip()
        raw = payload.get("items") or []
    elif isinstance(payload, list):
        fetch_date = today()
        raw = payload
    else:
        die("输入 JSON 必须是对象或数组")

    if not valid_day(fetch_date) or not isinstance(raw, list) or args.keep_days < 0:
        die("请检查 date、items 数组和保留天数")
    cutoff = ((datetime.now(CST) - timedelta(days=args.keep_days)).date().isoformat()
              if args.keep_days else "")
    incoming = [x for x in (normalize(i, fetch_date) for i in raw) if x and x["date"] >= cutoff]
    kept, rejected = [], {}
    for it in incoming:
        reason = quality_reason(it)
        if reason:
            rejected[reason] = rejected.get(reason, 0) + 1
        else:
            kept.append(it)
    if rejected:
        detail = "、".join("%s %d 条" % (describe_reason(k), v)
                          for k, v in sorted(rejected.items(), key=lambda kv: -kv[1]))
        print("     质量过滤：拦下 %d 条（%s）" % (sum(rejected.values()), detail))
    incoming = kept
    if not incoming:
        die("没有保留期内的合法新闻，请检查话题、日期、标题、链接与内容质量")

    with open(HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    try:
        seed, s, e = read_seed(html)
    except ValueError as exc:
        die(str(exc))
    if any(not isinstance(it, dict) or not valid_day(it.get("date"))
           or it.get("topic") not in VALID_TOPICS or not it.get("title") or not it.get("id")
           for it in seed):
        die("存量新闻格式异常，取消写入以免误删历史条目")

    # 先过滤过期数据。查重索引只用来判断新条目，避免顺带合并已有的同链接新闻。
    merged = [it for it in seed if it["date"] >= cutoff]
    pruned = len(seed) - len(merged)
    index = set()
    sim = SimilarIndex()
    for it in merged:
        index.add((it.get("url") or "").strip() or str(it["id"]))
        sim.add(it)

    added, dup_url, dup_title, added_items = 0, 0, 0, []
    for it in incoming:
        key = it["url"] or it["id"]
        # 1) 标题命中（同一新闻换了链接，或译法略有差异）
        #    官方渠道（LinkedIn 公司号）例外：它是一手信源，即使媒体已经报过同一件事，
        #    官方口径本身也值得留一条，不能被相似度去重吃掉。只跳过链接完全相同的情况。
        official = (it.get("cat") == "官方")
        if not official and sim.find(it["title"], it.get("topic")) is not None:
            dup_title += 1
            continue
        # 2) 链接完全相同
        if key in index:
            dup_url += 1
            continue
        index.add(key)
        sim.add(it)
        added_items.append(it)
        added += 1

    if dup_title:
        print("     标题去重：拦下 %d 条（同一新闻换了链接 / 译法不同，被反复抓到）" % dup_title)
    if dup_url:
        print("     链接去重：拦下 %d 条" % dup_url)

    # 仅在页面更新成功后记录新增，写盘失败或并发冲突时不会误报。
    def record_added():
        save_added(fetch_date, added_items)

    if not added and not pruned:
        save_page(HTML_PATH, html, html, on_success=record_added)
        print("[OK] 没有检测到变化，页面未改动")
        print("     本次无新增 / 无清理 / 总计 %d 条" % len(merged))
        return

    merged.extend(added_items)
    merged.sort(key=lambda i: (i["date"], i["topic"]), reverse=True)
    version = datetime.now(CST).strftime("%Y-%m-%dT%H:%M")
    new_html = render_block(html, "SEED_DATA", merged, s, e, version=version)
    save_page(HTML_PATH, html, new_html, None if args.no_backup else backup, record_added)

    counts = {}
    for i in merged:
        counts[i["topic"]] = counts.get(i["topic"], 0) + 1
    newest = merged[0]["date"] if merged else "-"

    print("[OK] 写入完成")
    print("     新增 %d 条 / 清理 %d 条 / 总计 %d 条" % (added, pruned, len(merged)))
    print("     育碧 %d 条，Temu %d 条" % (counts.get("ubisoft", 0), counts.get("temu", 0)))
    print("     最新日期 %s  数据版本 %s" % (newest, version))
    if added == 0:
        print("     提示：本次未新增，可能是内容与已抓取的重复")


if __name__ == "__main__":
    main()
