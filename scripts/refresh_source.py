#!/usr/bin/env python3
"""Actions 专用。每次在独立副本里抓取，只有完整且合规的变更才进入待提交页面。"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from validate_page import bounds, check_page, require

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = {
    "scripts/fetch_news.py": "SEED",
    "scripts/fetch_linkedin.py": "SEED",
    "scripts/fetch_steam.py": "STEAM",
    "scripts/fetch_youtube.py": "YOUTUBE",
    "scripts/localize_cards.py": "YOUTUBE",
}


def refresh(root, script, args):
    section = SECTIONS[script]
    page = root / "index.html"
    added = root / "inbox" / "added.json"
    before = page.read_bytes()
    with tempfile.TemporaryDirectory(prefix=".refresh-", dir=root) as temp:
        stage = Path(temp)
        candidate = stage / "index.html"
        digest = stage / "inbox" / "added.json"
        shutil.copytree(root / "scripts", stage / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(page, candidate)
        if section == "SEED" and added.is_file():
            digest.parent.mkdir()
            shutil.copyfile(added, digest)

        subprocess.run([sys.executable, script, *args], cwd=stage, check=True)
        after = candidate.read_bytes()
        if after == before:
            return "无变化"

        old, new = before.decode("utf-8"), after.decode("utf-8")
        data, _ = check_page(new)
        a, b = bounds(old, section)
        c, d = bounds(new, section)
        require(old[:a] == new[:c] and old[b:] == new[d:], f"拒绝 {section} 以外的改动")
        if section == "SEED":
            payload = json.loads(digest.read_text(encoding="utf-8"))
            require(isinstance(payload, dict) and isinstance(payload.get("items"), list)
                    and all(item in data["SEED"] for item in payload["items"]),
                    "早报与新闻列表不一致")
            added.parent.mkdir(exist_ok=True)

        require(page.read_bytes() == before, "抓取期间页面已改变，请重试")
        # 临时目录与目标在同一文件系统。单个文件替换是原子的。
        os.replace(candidate, page)
        if section == "SEED":
            os.replace(digest, added)
    return "已更新"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", choices=SECTIONS)
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    secret = {"scripts/fetch_linkedin.py": "LI_AT", "scripts/fetch_youtube.py": "YOUTUBE_API_KEY"}
    if args.script in secret and not os.environ.get(secret[args.script], "").strip():
        status = "未配置，已跳过"
    else:
        status = refresh(ROOT, args.script, args.args)
    print(f"{args.script} {status}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            print(f"status={status}", file=stream)


if __name__ == "__main__":
    main()
