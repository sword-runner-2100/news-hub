#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成「添加游戏」弹窗用的 Steam 游戏目录，写入 index.html 的 STEAM_CATALOG 块。

数据全部来自 Steam 官方公开接口与 SteamSpy 公开榜单，只读，不抓 SteamDB 页面：
    - 候选池：Steam 官方最多人在玩 Top 100 + SteamSpy 热门榜 / 拥有量前 1000
    - 每款游戏：IStoreBrowseService/GetItems 取简中名、英文名、开发商、方形社区图标（32px）
    - 图标地址：https://shared.akamai.steamstatic.com/community_assets/images/apps/<appid>/<hash>.jpg

用法：
    python3 scripts/build_steam_catalog.py            # 重新生成并写回 index.html
    python3 scripts/build_steam_catalog.py --limit 600
    python3 scripts/build_steam_catalog.py --dry-run  # 只打印统计，不改文件
"""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from page_io import atomic_write, inline_json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HTML = ROOT / "index.html"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
BROWSE = "https://api.steampowered.com/IStoreBrowseService/GetItems/v1/"
MOST_PLAYED = "https://api.steampowered.com/ISteamChartsService/GetMostPlayedGames/v1/"
SPY = "https://steamspy.com/api.php?request={req}"
ICON_BASE = "https://shared.akamai.steamstatic.com/community_assets/images/apps/{appid}/{icon}.jpg"
START = "/* <<<STEAM_CATALOG_START>>> */"
END = "/* <<<STEAM_CATALOG_END>>> */"
BATCH = 200
SKIP = re.compile(
    r"\b(demo|playtest|beta|soundtrack|ost|artbook|art book|wallpaper engine|dedicated server|sdk|"
    r"benchmark|test server|public test|prologue)\b|试玩|测试服|壁纸引擎|原声|音乐原声",
    re.I)
ICON_RE = re.compile(r"[0-9a-f]{32,64}")


def get_json(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def candidate_ids(limit):
    seen, ids = set(), []

    def add(appid):
        try:
            appid = int(appid)
        except (TypeError, ValueError):
            return
        if appid > 0 and appid not in seen:
            seen.add(appid)
            ids.append(appid)

    try:
        for row in get_json(MOST_PLAYED)["response"]["ranks"]:
            add(row.get("appid"))
        print("[榜单] Steam 最多人在玩：%d 个" % len(ids))
    except Exception as ex:  # 单一榜单失败不影响其他来源
        print("[警告] 官方热门榜获取失败：%s" % ex)
    for req in ("top100in2weeks", "top100forever"):
        before = len(ids)
        try:
            for key in get_json(SPY.format(req=req)):
                add(key)
            print("[榜单] SteamSpy %s：+%d" % (req, len(ids) - before))
        except Exception as ex:
            print("[警告] SteamSpy %s 获取失败：%s" % (req, ex))
    before = len(ids)
    try:
        for key in get_json(SPY.format(req="all") + "&page=0"):
            add(key)
        print("[榜单] SteamSpy all(p0)：+%d" % (len(ids) - before))
    except Exception as ex:
        print("[警告] SteamSpy all 获取失败：%s" % ex)
    return ids[:limit]


def batch_items(ids, lang):
    out = {}
    for i in range(0, len(ids), BATCH):
        chunk = ids[i:i + BATCH]
        payload = {"ids": [{"appid": a} for a in chunk],
                   "context": {"country_code": "CN", "language": lang},
                   "data_request": {"include_assets": True, "include_basic_info": True}}
        url = BROWSE + "?" + urllib.parse.urlencode({"input_json": json.dumps(payload, separators=(",", ":"))})
        data = get_json(url, timeout=50)
        for item in data.get("response", {}).get("store_items", []):
            if item.get("success") and item.get("appid"):
                out[str(item["appid"])] = item
    return out


def build(limit):
    ids = candidate_ids(limit)
    zh = batch_items(ids, "schinese")
    en = batch_items(ids, "english")
    rows = []
    for appid in ids:
        it = zh.get(str(appid))
        if not it or it.get("item_type") != 0 or it.get("type") != 0:
            continue
        name_zh = (it.get("name") or "").strip()
        if not name_zh or SKIP.search(name_zh):
            continue
        other = en.get(str(appid)) or {}
        name_en = (other.get("name") or name_zh).strip()
        icon = (it.get("assets") or {}).get("community_icon") or ""
        if not ICON_RE.fullmatch(icon):
            continue
        devs = [d.get("name", "").strip() for d in (it.get("basic_info") or {}).get("developers") or []
                if d.get("name")]
        dev = " / ".join(devs[:2])
        rows.append([appid, name_zh, "" if name_en == name_zh else name_en, dev, icon])
    return rows


def embed(html, rows):
    if html.count(START) != 1 or html.count(END) != 1 or html.index(START) > html.index(END):
        raise ValueError("STEAM_CATALOG 标记缺失、重复或顺序错误")
    left = html.index(START) + len(START)
    right = html.index(END)
    body = "\nconst STEAM_CATALOG = " + inline_json(rows) + ";\n"
    return html[:left] + body + html[right:]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=1000, help="目录最多收录多少款游戏")
    ap.add_argument("--html", type=Path, default=HTML)
    ap.add_argument("--dry-run", action="store_true", help="只输出统计，不改写文件")
    args = ap.parse_args()

    rows = build(args.limit)
    if not rows:
        sys.exit("没有拿到任何游戏数据，index.html 未改动")
    if args.dry_run:
        print("候选通过 %d 款，前 8 款：" % len(rows))
        for row in rows[:8]:
            print(" ", row[:4], row[4][:8])
        return
    html = args.html.read_text(encoding="utf-8")
    revised = embed(html, rows)
    atomic_write(args.html, revised)
    print("[OK] 已写入 %s：%d 款游戏，页面 %d → %d 字节" %
          (args.html.name, len(rows), len(html.encode("utf-8")), len(revised.encode("utf-8"))))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit("生成失败：%s" % exc)
