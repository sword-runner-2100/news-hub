"""离线验证 fetch_steam 读取页面关注列表与回退逻辑（不联网）。"""
import tempfile
import unittest
from pathlib import Path

import fetch_steam
from test_validate_page import fixture

ICON = "https://shared.akamai.steamstatic.com/community_assets/images/apps/730/" + "a" * 40 + ".jpg"


class FetchSteamListTest(unittest.TestCase):
    def test_load_apps_reads_page_without_network(self):
        extra = {"appId": "730", "name": "Counter-Strike 2", "nameCn": "CS2", "abbr": "CS2",
                 "dev": "Valve", "icon": ICON, "current": 1, "peak24h": 2,
                 "daily": [{"date": "2026-12-29", "peak": 2, "avg": 1, "n": 3}]}
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "index.html"
            page.write_text(fixture(extra_games=[extra]), encoding="utf-8")
            apps = fetch_steam.load_apps(str(page))
        self.assertEqual([a["appId"] for a in apps], ["2507950", "2073620", "730"])
        self.assertEqual(apps[2]["icon"], ICON)
        self.assertEqual(apps[2]["nameCn"], "CS2")

    def test_load_apps_falls_back(self):
        apps = fetch_steam.load_apps("/nonexistent/index.html")
        self.assertEqual([a["appId"] for a in apps], ["2507950", "2073620"])


if __name__ == "__main__":
    unittest.main()
