"""离线验证 fetch_steam 读取页面关注列表、回退逻辑与全量历史聚合。"""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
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

    def test_summarize_keeps_all_available_history(self):
        end = datetime(2026, 12, 29, 12, tzinfo=timezone.utc)
        series = [[int((end - timedelta(days=n)).timestamp() * 1000), 1000 + (365 - n) * 10]
                  for n in range(365, -1, -1)]
        app = {"appId": "730", "name": "Counter-Strike 2", "nameCn": "CS2", "abbr": "CS2", "dev": "Valve"}
        info = fetch_steam.summarize(app, series, 7)
        self.assertEqual(len(info["daily"]), 7)
        self.assertEqual(len(info["history"]), 366)
        self.assertEqual(info["history"][0]["date"], "2025-12-29")
        self.assertEqual(info["history"][-1]["date"], "2026-12-29")
        dates = [r["date"] for r in info["history"]]
        self.assertEqual(dates, sorted(set(dates)))
        self.assertEqual(info["history"][-7:], info["daily"])
        self.assertEqual(info["current"], 4650)
        self.assertEqual(info["peak24h"], 4650)

    def test_sparse_history_uses_utc_sampling_dates_without_filling_gaps(self):
        def sample(iso, count):
            return [int(datetime.fromisoformat(iso + "+00:00").timestamp() * 1000), count]

        series = [sample("2012-07-01T00:00", 700), sample("2026-12-22T23:59", 80),
                  sample("2026-12-23T00:00", 30), sample("2026-12-29T01:00", 10),
                  sample("2026-12-29T00:00", 20)]
        info = fetch_steam.summarize({"appId": "730"}, series, 7)
        self.assertEqual([r["date"] for r in info["history"]],
                         ["2012-07-01", "2026-12-22", "2026-12-23", "2026-12-29"])
        self.assertEqual(info["daily"], [{"date": "2026-12-23", "peak": 30, "avg": 30, "n": 1},
                                         {"date": "2026-12-29", "peak": 20, "avg": 15, "n": 2}])
        self.assertEqual(info["allTimePeak"], 700)
        self.assertEqual(info["allTimePeakDate"], "2012-07")
        self.assertEqual(info["current"], 10)
        self.assertEqual(info["peak24h"], 20)


if __name__ == "__main__":
    unittest.main()
