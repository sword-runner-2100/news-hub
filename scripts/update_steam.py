#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日新闻汇总台 —— Steam 在线人数数据更新脚本

用法：
    python3 update_steam.py --file inbox/steam-2026-08-30.json

输入 JSON 格式：
{
  "updatedAt": "2026-08-30T09:00",          # 可选，缺省取当前时间
  "games": [
    {
      "appId": "2507950",                    # 必填，用来定位是哪个游戏
      "current": 78862,                      # 当前在线
      "peak24h": 112831,                     # 24 小时峰值
      "allTimePeak": 247028,                 # 历史峰值
      "allTimePeakDate": "2025-09",          # 历史峰值日期（月度点，精确到月）
      "daily": [                             # 可选；给了就整段替换，不给就只更新上面的实时数字
        {"date":"2026-08-23","peak":112632,"avg":64956,"n":24},
        {"date":"2026-08-29","peak":82661,"avg":62360,"n":12}
      ]
    }
  ]
}

说明：
    - daily 数组按日期升序；peak=当日峰值、avg=当日均值、n=当日采样次数
    - 最后一天通常采样不完整（当天还没过完），页面会把末段画成虚线
    - 只传需要更新的游戏即可，未提及的游戏保持原样
    - 每次改动前自动备份 index.html 到 backups/（保留最近 10 份）
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone

from page_io import (backup_page, balanced_object, eval_js_object, inline_json, read_block,
                     render_block, save_page, valid_day, valid_minute)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML_PATH = os.path.join(ROOT, "index.html")
BACKUP_DIR = os.path.join(ROOT, "backups")
START_MARK = "/* <<<STEAM_DATA_START>>> */"
END_MARK = "/* <<<STEAM_DATA_END>>> */"
CST = timezone(timedelta(hours=8))
LIVE_FIELDS = ("current", "peak24h", "allTimePeak", "allTimePeakDate")
SERIES_FIELDS = ("daily", "monthly", "history")
SERIES_LABELS = {"daily": "日度序列", "monthly": "月度表", "history": "历史序列"}


def die(msg):
    print("[FAIL] " + msg, file=sys.stderr)
    sys.exit(1)


def backup():
    return backup_page(HTML_PATH, BACKUP_DIR)


def valid_series(rows, detailed):
    if rows is None:
        return True
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        return False
    if not detailed:
        return True
    def count(n):
        return type(n) is int and n >= 0
    last_day = ""
    for row in rows:
        if not valid_day(row.get("date")) or row["date"] <= last_day:
            return False
        if not all(count(row.get(k)) for k in ("peak", "avg", "n")):
            return False
        if not row["n"] or row["avg"] > row["peak"]:
            return False
        last_day = row["date"]
    return True


def valid_counts(game):
    def count(n):
        return type(n) is int and n >= 0

    if any(game.get(k) is not None and not count(game[k]) for k in LIVE_FIELDS[:3]):
        return False
    month = game.get("allTimePeakDate")
    if month is not None and not (isinstance(month, str) and valid_day(month + "-01")):
        return False
    for key in SERIES_FIELDS:
        if not valid_series(game.get(key), detailed=key in ("daily", "history")):
            return False
    return len(game.get("history") or []) <= 200


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="待导入的 Steam 数据 JSON 路径")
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

    incoming = payload.get("games") if isinstance(payload, dict) else None
    if not isinstance(incoming, list) or not incoming:
        die("JSON 里没有 games 数组")

    if payload.get("updatedAt") and not valid_minute(payload["updatedAt"]):
        die("请使用 YYYY-MM-DDTHH:MM 格式的更新日期")
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    try:
        data, s, e = read_block(html, "STEAM_DATA")
    except ValueError as ex:
        die("STEAM_DATA 解析失败：%s" % ex)

    by_id = {str(g.get("appId")): g for g in data.get("games", [])}
    changed = []
    received = set()
    for ing in incoming:
        if not isinstance(ing, dict) or not valid_counts(ing):
            die("Steam 人数或日期序列异常，保留原页面")
        aid = str(ing.get("appId") or "").strip()
        if not aid:
            continue
        g = by_id.get(aid)
        if not g:
            print("     跳过：页面里没有 AppID %s" % aid)
            continue
        if ing.get("current") is not None:
            received.add(aid)
        touched = []
        for f in LIVE_FIELDS:
            if ing.get(f) is not None:
                old = g.get(f)
                if old != ing[f]:
                    g[f] = ing[f]
                    touched.append("%s %s→%s" % (f, old, ing[f]))
        for fld in SERIES_FIELDS:
            rows = ing.get(fld)
            if isinstance(rows, list) and rows:
                if g.get(fld) != rows:
                    g[fld] = rows
                    touched.append("%s %d 天" % (SERIES_LABELS.get(fld, fld), len(rows)))
        if touched:
            changed.append((g.get("abbr") or aid, touched))

    if not changed:
        print("[OK] 没有检测到变化，页面未改动")
        return

    # 一款游戏抓取失败时，该款保留之前的时刻，不借用另一款游戏的新时间。
    for aid, game in by_id.items():
        if aid in received:
            game.pop("updatedAt", None)
        elif data.get("updatedAt"):
            game.setdefault("updatedAt", data["updatedAt"])
    data["updatedAt"] = str(payload.get("updatedAt") or datetime.now(CST).strftime("%Y-%m-%dT%H:%M"))

    new_html = render_block(html, "STEAM_DATA", data, s, e)
    save_page(HTML_PATH, html, new_html, None if args.no_backup else backup)

    print("[OK] Steam 数据已更新（%s）" % data["updatedAt"])
    for abbr, touched in changed:
        print("     %s：%s" % (abbr, "；".join(touched)))


if __name__ == "__main__":
    main()
