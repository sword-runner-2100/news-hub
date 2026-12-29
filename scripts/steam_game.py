#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Actions 专用：根据工作流输入在云端清单（index.html 的 STEAM_DATA.games）里添加或移除一款 Steam 游戏。

由 .github/workflows/steam-game.yml 的 workflow_dispatch 调用。页面在站长一次性连接 GitHub 令牌后
会直接触发该工作流，不需要在 GitHub 上确认；本地也可手动运行调试：

    python3 scripts/steam_game.py --action add --appid 730
    python3 scripts/steam_game.py --action remove --appid 730
    python3 scripts/steam_game.py --action add --appid 730 --dry-run

添加：用 Steam 官方 IStoreBrowseService 取简中名、英文名、开发商与方形图标，用 SteamCharts 取近 7 天
      与近 180 天（30 日 / 半年视图用）的日度数据，整页校验通过后才写回；最多同时保留 MAX_GAMES 款。
移除：从 STEAM_DATA.games 删除对应 AppID（至少保留一款游戏）；不做网络请求。
结果写入 GITHUB_OUTPUT（changed / summary / game / revision 由工作流补），工作流负责提交、推送与 Pages 构建。
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from page_io import backup_page, read_block, render_block, save_page  # noqa: E402
from validate_page import check_page  # noqa: E402
import fetch_steam  # noqa: E402

HTML_PATH = ROOT / "index.html"
BACKUP_DIR = ROOT / "backups"
CST = timezone(timedelta(hours=8))
BROWSE = "https://api.steampowered.com/IStoreBrowseService/GetItems/v1/"
ICON_BASE = "https://shared.akamai.steamstatic.com/community_assets/images/apps/{appid}/{icon}.jpg"
MAX_GAMES = 10
ICON_RE = re.compile(r"[0-9a-f]{32,64}")
APPID_RE = re.compile(r"^\d{3,9}$")


def log(message):
    print(message, flush=True)


def write_output(**values):
    path = os.environ.get("GITHUB_OUTPUT")
    if not path:
        return
    with open(path, "a", encoding="utf-8") as stream:
        for key, value in values.items():
            text = str(value).replace("\r", " ").replace("\n", " ")
            stream.write("%s=%s\n" % (key, text))


def steam_get_json(url, timeout=30):
    request = urllib.request.Request(url, headers={"User-Agent": fetch_steam.UA, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _browse(app_id, language, opener=steam_get_json):
    payload = {
        "ids": [{"appid": int(app_id)}],
        "context": {"country_code": "CN", "language": language},
        "data_request": {"include_assets": True, "include_basic_info": True},
    }
    url = BROWSE + "?" + urllib.parse.urlencode({"input_json": json.dumps(payload, separators=(",", ":"))})
    items = (opener(url) or {}).get("response", {}).get("store_items") or []
    for item in items:
        if str(item.get("appid")) == str(app_id) and item.get("success"):
            return item
    return None


def fetch_meta(app_id, browse=_browse):
    """返回 {appId, name, nameCn, dev, icon}；不是商店里的游戏时返回 None。"""
    zh = browse(app_id, "schinese")
    time.sleep(0.3)
    en = browse(app_id, "english")
    if not zh or zh.get("item_type") != 0 or zh.get("type") != 0:
        return None
    name_cn = (zh.get("name") or "").strip()
    name_en = ((en or {}).get("name") or name_cn).strip()
    if not name_cn:
        return None
    icon = ((zh.get("assets") or {}).get("community_icon") or "").strip()
    if not ICON_RE.fullmatch(icon):
        return None
    devs = [str(d.get("name") or "").strip() for d in (zh.get("basic_info") or {}).get("developers") or []
            if d.get("name")]
    return {"appId": str(app_id), "name": name_en or name_cn, "nameCn": name_cn,
            "dev": " / ".join(devs[:2]), "icon": ICON_BASE.format(appid=app_id, icon=icon)}


def make_abbr(name_en, name_cn, taken):
    words = [w for w in re.split(r"[^A-Za-z0-9]+", name_en or "") if w]
    if len(words) > 1:
        base = "".join(w[0] for w in words[:4]).upper()
    elif words:
        base = words[0][:3].upper()
    else:
        base = re.sub(r"[^A-Za-z0-9\u4e00-\u9fff]", "", name_cn or "")[:2].upper() or "G"
    base = base[:4]
    candidate, n = base, 2
    while candidate in taken:
        candidate = (base[:3] + str(n)) if len(base) >= 3 else (base + str(n))
        n += 1
    return candidate


def apply_add(html, app_id, meta, series, now, days=7):
    """在内存里追加游戏并校验页面。返回 (new_html, entry, status)，status 为 added 或 exists。"""
    data, start, end = read_block(html, "STEAM_DATA")
    games = data.get("games") or []
    if any(str(g.get("appId")) == str(app_id) for g in games):
        return html, None, "exists"
    if len(games) >= MAX_GAMES:
        raise ValueError("看板最多同时跟踪 %d 款游戏，请先删除一款再添加" % MAX_GAMES)
    taken = {g.get("abbr") for g in games}
    profile = dict(meta)
    profile["abbr"] = make_abbr(profile.get("name", ""), profile.get("nameCn", ""), taken)
    entry = fetch_steam.summarize(profile, series, days)
    if not entry or not entry.get("daily"):
        raise ValueError("SteamCharts 暂无该游戏的在线人数数据")
    if not entry.get("history"):
        entry["history"] = list(entry["daily"])
    previous = data.get("updatedAt")
    for game in games:
        # 旧游戏保留它们各自的获取时间；新抓的这款是最新时间。
        if previous:
            game.setdefault("updatedAt", previous)
    data["games"] = games + [entry]
    data["updatedAt"] = now.strftime("%Y-%m-%dT%H:%M")
    revised = render_block(html, "STEAM_DATA", data, start, end)
    check_page(revised)
    return revised, entry, "added"


def apply_remove(html, app_id):
    """删除指定 AppID。返回 (new_html, removed_entry, status)，status 为 removed 或 missing。"""
    data, start, end = read_block(html, "STEAM_DATA")
    games = data.get("games") or []
    left = [g for g in games if str(g.get("appId")) != str(app_id)]
    if len(left) == len(games):
        return html, None, "missing"
    if not left:
        raise ValueError("至少保留一款游戏，不能把看板清空")
    removed = next(g for g in games if str(g.get("appId")) == str(app_id))
    data["games"] = left
    revised = render_block(html, "STEAM_DATA", data, start, end)
    check_page(revised)
    return revised, removed, "removed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", required=True, choices=("add", "remove"))
    parser.add_argument("--appid", required=True, help="Steam AppID，3~9 位数字")
    parser.add_argument("--days", type=int, default=7, help="daily 字段保留天数，默认 7（history 固定 180 天）")
    parser.add_argument("--dry-run", action="store_true", help="只打印结果，不修改页面")
    args = parser.parse_args()

    app_id = str(args.appid).strip()
    if not APPID_RE.fullmatch(app_id):
        log("[FAIL] AppID 格式不正确：%r" % args.appid)
        write_output(changed="false", summary="AppID 格式不正确")
        sys.exit(1)

    now = datetime.now(CST)
    html = HTML_PATH.read_text(encoding="utf-8")

    if args.action == "remove":
        try:
            revised, removed, status = apply_remove(html, app_id)
        except ValueError as error:
            log("[FAIL] " + str(error))
            write_output(changed="false", summary=str(error))
            sys.exit(1)
        if status == "missing":
            message = "AppID %s 不在云端清单里，无需移除" % app_id
            log("[OK] " + message)
            write_output(changed="false", summary=message)
            return
        name = removed.get("nameCn") or removed.get("name") or app_id
        if args.dry_run:
            log("[DRY] 将移除「%s」（AppID %s）" % (name, app_id))
            return
        save_page(HTML_PATH, html, revised, lambda: backup_page(HTML_PATH, BACKUP_DIR))
        message = "已从云端清单移除「%s」（AppID %s）" % (name, app_id)
        log("[OK] " + message)
        write_output(changed="true", summary=message, game=name)
        return

    try:
        data = read_block(html, "STEAM_DATA")[0]
    except ValueError as error:
        log("[FAIL] 页面解析失败：%s" % error)
        write_output(changed="false", summary="页面解析失败")
        sys.exit(1)
    if any(str(g.get("appId")) == app_id for g in data.get("games") or []):
        message = "AppID %s 已经在云端清单里" % app_id
        log("[OK] " + message)
        write_output(changed="false", summary=message)
        return

    meta = fetch_meta(app_id)
    if not meta:
        message = "Steam 商店里找不到 AppID %s 对应的游戏，页面未改动" % app_id
        log("[FAIL] " + message)
        write_output(changed="false", summary=message)
        sys.exit(1)
    try:
        series = fetch_steam.fetch_series(app_id)
    except Exception as error:
        message = "SteamCharts 数据获取失败：%s" % str(error)[:120]
        log("[FAIL] " + message)
        write_output(changed="false", summary=message)
        sys.exit(1)
    try:
        revised, entry, status = apply_add(html, app_id, meta, series, now, args.days)
    except ValueError as error:
        message = "添加失败：%s" % error
        log("[FAIL] " + message)
        write_output(changed="false", summary=message)
        sys.exit(1)
    if status == "exists":
        message = "AppID %s 已经在云端清单里" % app_id
        log("[OK] " + message)
        write_output(changed="false", summary=message)
        return

    detail = "「%s」（%s）当前 %s 人在线，24 小时峰值 %s 人，历史序列 %d 天" % (
        entry["nameCn"], entry["name"], format(entry["current"], ","),
        format(entry["peak24h"], ","), len(entry.get("history") or []))
    if args.dry_run:
        log("[DRY] 将添加 " + detail)
        return
    save_page(HTML_PATH, html, revised, lambda: backup_page(HTML_PATH, BACKUP_DIR))
    message = "已添加 " + detail
    log("[OK] " + message)
    write_output(changed="true", summary=message, game=entry["nameCn"])


if __name__ == "__main__":
    main()
