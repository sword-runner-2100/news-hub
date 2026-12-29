#!/usr/bin/env python3
"""按需补译 index.html 的 YouTube 数据。正常合并自动执行相同的补译。"""
import argparse

from update_youtube import HTML_PATH, backup
from page_io import read_block, render_block, save_page
from youtube_zh import pending, translate_videos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="只统计，不联网或改动文件")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="只请求前 N 个未缓存片段")
    args = ap.parse_args()
    with open(HTML_PATH, encoding="utf-8") as f:
        html = f.read()
    data, s, e = read_block(html, "YOUTUBE_DATA")
    videos = data["videos"]
    print("[INFO] 视频 %s 条，待译唯一片段 %s 个" % (len(videos), len(pending(videos))))
    if args.dry_run:
        return
    if translate_videos(videos, workers=args.workers, limit=args.limit, budget=300):
        revised = render_block(html, "YOUTUBE_DATA", data, s, e)
        save_page(HTML_PATH, html, revised, backup)


if __name__ == "__main__":
    main()
