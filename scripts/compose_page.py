#!/usr/bin/env python3
"""升级辅助。使用新界面和指定仓库的现有数据，另存候选页面，不写回任一输入。"""
import argparse
import re
import sys
from pathlib import Path

from validate_page import SECTIONS, bounds, check_page, require

TEMPLATE = Path(__file__).resolve().parents[1] / "index.html"


def version(html, data, section):
    if section == "SEED":
        a, b = bounds(html, section)
        return re.search(r'const\s+DATA_VERSION\s*=\s*"([^"]+)"\s*;\s*$', html[a:b])[1]
    return data[section]["updatedAt"]


def compose(template, existing):
    baseline, _ = check_page(template)
    data, _ = check_page(existing)
    result = template
    for key in SECTIONS:
        start, end = bounds(result, key)
        left, right = bounds(existing, key)
        # 同一分钟内也可能补入官方帖或修订字幕，时间相同以用户的当前数据为准。
        require(version(existing, data, key) >= version(template, baseline, key),
                f"指定的 {key} 比模板更旧，未生成文件。请先确认数据来源。")
        result = result[:start] + existing[left:right] + result[end:]
    require(check_page(result)[0] == data, "候选页与指定数据不一致")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="现有仓库最新的 index.html")
    parser.add_argument("--output", type=Path, required=True, help="新建 HTML 路径，不覆盖任何文件")
    args = parser.parse_args()
    result = compose(TEMPLATE.read_text(encoding="utf-8"), args.data.read_text(encoding="utf-8"))
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(result)
    print("已生成候选页面，保留指定仓库的新闻、视频及 Steam 数据。", args.output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as err:
        sys.exit(f"生成失败，{err}")
