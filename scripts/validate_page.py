#!/usr/bin/env python3
"""离线检查单文件页面，命令行加 --check-js 可用 Node 额外检查语法，绝不执行页面。"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

from page_io import STRICT_JSON, valid_day, valid_minute

SECTIONS = ("SEED", "STEAM", "YOUTUBE")
CATALOG_START = "/* <<<STEAM_CATALOG_START>>> */"
CATALOG_END = "/* <<<STEAM_CATALOG_END>>> */"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bounds(html, section):
    start = f"/* <<<{section}_DATA_START>>> */"
    end = f"/* <<<{section}_DATA_END>>> */"
    require(html.count(start) == html.count(end) == 1, f"{section} 标记缺失或重复")
    return html.index(start) + len(start), html.index(end)


def read_blocks(html):
    """只接受 JSON 赋值，字符串内的 ]; 和花括号不影响解析。"""
    data = {}
    last = 0
    for section in SECTIONS:
        left, right = bounds(html, section)
        require(last < left < right, f"{section} 标记顺序错误")
        last = right
        block = html[left:right]
        require("<" not in block, f"{section} 中有未转义的 <")
        start = re.match(rf"\s*const\s+{section}_DATA\s*=\s*", block)
        require(start, f"缺少 {section}_DATA 赋值")
        data[section], end = STRICT_JSON.raw_decode(block, start.end())
        tail = block[end:].strip()
        if section == "SEED":
            version = re.fullmatch(r';\s*const\s+DATA_VERSION\s*=\s*"([0-9T:-]+)"\s*;', tail)
            require(version and valid_minute(version.group(1)), "新闻版本号异常或有多余内容")
        else:
            require(tail == ";", f"{section} 赋值后有多余内容")
    return data


def check_page(html):
    data = read_blocks(html)
    news, steam, youtube = (data[s] for s in SECTIONS)
    require(isinstance(news, list) and news, "新闻列表为空或格式错误")
    seen = set()
    for i, item in enumerate(news, 1):
        require(isinstance(item, dict) and item.get("topic") in ("ubisoft", "temu")
                and all(isinstance(item.get(k), str) and item[k].strip()
                        for k in ("id", "date", "title")), f"第 {i} 条新闻字段异常")
        require(valid_day(item["date"]), f"第 {i} 条新闻日期异常")
        url = item.get("url", "")
        require(isinstance(url, str) and (not url or url.startswith(("http://", "https://"))),
                f"第 {i} 条新闻链接异常")
        key = item["id"], url
        require(key not in seen, f"第 {i} 条新闻复合键重复")
        seen.add(key)

    for section in (steam, youtube):
        require(isinstance(section, dict) and valid_minute(section.get("updatedAt")),
                "更新日期缺失或格式异常")
    games = steam.get("games")
    # 默认清单由维护者管理，至少保留一款且 AppID 不重复。
    require(isinstance(games, list) and len(games) >= 1, "Steam 游戏缺失或格式错误")
    game_ids = [str(g.get("appId")) if isinstance(g, dict) else "" for g in games]
    require(all(re.fullmatch(r"\d{3,9}", gid) for gid in game_ids)
            and len(set(game_ids)) == len(game_ids), "Steam AppID 异常或重复")
    for game in games:
        days = game.get("daily")
        require("updatedAt" not in game or valid_minute(game["updatedAt"]), "Steam 单款游戏时间异常")
        require(isinstance(game.get("nameCn"), str) and game["nameCn"].strip(), "Steam 名称缺失")
        require(game.get("icon") is None or (isinstance(game["icon"], str)
                and game["icon"].startswith("https://")), "Steam 图标地址异常")
        require(isinstance(days, list) and 1 <= len(days) <= 7, "Steam 日数据异常")
        for row, keys in [(game, ("current", "peak24h"))] + [(d, ("peak", "avg")) for d in days]:
            require(isinstance(row, dict) and all(type(row.get(k)) is int and row[k] >= 0
                    for k in keys), "Steam 人数缺失或异常")
        dates = [day.get("date") for day in days]
        require(all(map(valid_day, dates)) and dates == sorted(set(dates)), "Steam 日期错误或重复")
        history = game.get("history")
        if history is not None:
            require(isinstance(history, list) and history, "Steam 历史序列为空或格式错误")
            hdates = []
            for row in history:
                require(isinstance(row, dict) and valid_day(row.get("date"))
                        and all(type(row.get(k)) is int and row[k] >= 0 for k in ("peak", "avg", "n"))
                        and row.get("n") and row["avg"] <= row["peak"], "Steam 历史序列数据异常")
                hdates.append(row["date"])
            require(hdates == sorted(set(hdates)), "Steam 历史序列日期错误或重复")

    videos = youtube.get("videos")
    require(isinstance(videos, list) and videos, "视频列表为空或格式错误")
    stats = youtube.get("stats")
    if isinstance(stats, dict) and "videos" in stats:
        require(stats["videos"] == len(videos),
                f"视频统计数 stats.videos ({stats['videos']}) 与实际视频数 ({len(videos)}) 不一致")
    ids = set()
    for video in videos:
        require(isinstance(video, dict) and isinstance(video.get("title"), str)
                and video["title"].strip() and isinstance(video.get("videoId"), str)
                and re.fullmatch(r"[A-Za-z0-9_-]{11}", video["videoId"]), "视频标题或 ID 异常")
        require(valid_day(video.get("fetchedAt")), "视频上榜日期错误")
        require(isinstance(video.get("intro", ""), str), "视频 intro 格式错误")
        require(video.get("briefSource") is None
                or video.get("briefSource") in ("transcript", "description", "metadata", "mixed", "curated", "none"),
                "视频 briefSource 异常")
        summary = video.get("summary")
        if summary is not None:
            require(isinstance(summary, dict), "视频 summary 格式错误")
            require(isinstance(summary.get("basis", ""), str) and isinstance(summary.get("basisText", ""), str)
                    and isinstance(summary.get("coverage", ""), str), "视频 summary 说明字段错误")
            require(isinstance(summary.get("sections", []), list)
                    and all(isinstance(x, dict) and isinstance(x.get("label"), str) and isinstance(x.get("text"), str)
                            for x in summary.get("sections", [])), "视频 summary.sections 格式错误")
            require(isinstance(summary.get("timeline", []), list)
                    and all(isinstance(x, dict) and isinstance(x.get("t"), str) and isinstance(x.get("s"), str)
                            for x in summary.get("timeline", [])), "视频 summary.timeline 格式错误")
            require(isinstance(summary.get("chapters", []), list)
                    and all(isinstance(x, dict) and isinstance(x.get("t"), str) and isinstance(x.get("s"), str)
                            for x in summary.get("chapters", [])), "视频 summary.chapters 格式错误")
        for key in ("briefPoints", "discussion"):
            rows = video.get(key, [])
            require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows),
                    f"视频 {key} 格式错误")
        for d in video.get("discussion", []):
            if "topic" in d:
                require(isinstance(d.get("topic"), str) and d["topic"].strip(), "视频讨论主题缺失")
                require(isinstance(d.get("points"), list) and all(
                    (isinstance(r, dict) and isinstance(r.get("s"), str) and r["s"].strip())
                    or (isinstance(r, str) and r.strip()) for r in d["points"]), "视频讨论要点格式错误")
            else:
                require(isinstance(d.get("s"), str) and d["s"].strip(), "视频讨论要点格式错误")
        tendency = video.get("tendency")
        if tendency is not None:
            require(isinstance(tendency, dict)
                    and tendency.get("label") in ("正向", "负向", "中性", "分歧", "证据不足")
                    and isinstance(tendency.get("reason"), str) and tendency["reason"].strip()
                    and isinstance(tendency.get("scope"), str) and tendency["scope"].strip(),
                    "视频 tendency 格式错误")
        for key in ("comments", "topComments"):
            rows = video.get(key, [])
            require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows),
                    f"视频 {key} 格式错误")
            if key == "comments":
                require(all(isinstance(r.get("text"), str) and r["text"].strip() for r in rows),
                        "视频 comments 缺少文本")
        for key in ("summaryPoints", "chapters"):
            rows = video.get(key, [])
            require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows),
                    f"视频 {key} 格式错误")
        zones = video.get("coverZh", [])
        require(isinstance(zones, list) and all(isinstance(row, list) and len(row) == 5
                and all(type(n) in (int, float) for n in row[:4]) and isinstance(row[4], str)
                for row in zones), "视频封面标注格式错误")
        ids.add(video["videoId"])
    require(len(ids) == len(videos), "视频 ID 重复")

    scripts = re.findall(r"<script\b[^>]*>(.*?)</script\s*>", html, re.S | re.I)
    for section in SECTIONS:
        require(any(f"/* <<<{section}_DATA_START>>> */" in script
                    and f"/* <<<{section}_DATA_END>>> */" in script
                    for script in scripts), f"{section} 数据未放在完整脚本中")
    require(html.rstrip().lower().endswith("</html>"), "页面末尾不完整")
    check_catalog(html)
    return data, scripts


def check_catalog(html):
    """「添加游戏」弹窗的搜索目录（可选块）：存在时校验结构与唯一性。"""
    if CATALOG_START not in html and CATALOG_END not in html:
        return
    require(html.count(CATALOG_START) == 1 and html.count(CATALOG_END) == 1
            and html.index(CATALOG_START) < html.index(CATALOG_END), "STEAM_CATALOG 标记缺失、重复或顺序错误")
    block = html[html.index(CATALOG_START) + len(CATALOG_START):html.index(CATALOG_END)]
    require("<" not in block, "STEAM_CATALOG 中有未转义的 <")
    start = re.match(r"\s*const\s+STEAM_CATALOG\s*=\s*", block)
    require(start, "缺少 STEAM_CATALOG 赋值")
    rows, end = STRICT_JSON.raw_decode(block, start.end())
    require(block[end:].strip() == ";", "STEAM_CATALOG 赋值后有多余内容")
    require(isinstance(rows, list) and rows, "STEAM_CATALOG 为空")
    seen = set()
    for row in rows:
        require(isinstance(row, list) and len(row) == 5 and type(row[0]) is int and row[0] > 0
                and isinstance(row[1], str) and row[1].strip() and isinstance(row[2], str)
                and isinstance(row[3], str) and isinstance(row[4], str)
                and re.fullmatch(r"[0-9a-f]{32,64}", row[4]) is not None,
                "STEAM_CATALOG 条目格式异常")
        require(row[0] not in seen, "STEAM_CATALOG AppID 重复")
        seen.add(row[0])


def check_js(scripts):
    for i, script in enumerate(scripts, 1):
        # 只检查语法，不执行抓取内容。语法错误时避免把整行视频 JSON 输出到日志。
        result = subprocess.run(["node", "--check", "-"], input=script, text=True,
                                capture_output=True, timeout=20)
        require(result.returncode == 0, f"第 {i} 段脚本语法错误，{result.stderr[:120]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=Path(__file__).resolve().parents[1] / "index.html")
    parser.add_argument("--check-js", action="store_true")
    args = parser.parse_args()
    data, scripts = check_page(args.path.read_text(encoding="utf-8"))
    if args.check_js:
        check_js(scripts)
    print(f"页面校验通过，新闻 {len(data['SEED'])} 条，视频 {len(data['YOUTUBE']['videos'])} 条。")
    for game in data["STEAM"]["games"]:
        when = game.get("updatedAt") or data["STEAM"]["updatedAt"]
        print(f"- {game['nameCn']} 于 {when} 获取，在线 {game['current']:,} 人，24 小时峰值 {game['peak24h']:,} 人。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"页面校验失败，{exc}")
