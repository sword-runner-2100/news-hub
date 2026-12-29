"""离线验证默认游戏增删脚本的元数据解析、全量历史、移除、幂等与上限。"""
import unittest
from datetime import datetime, timedelta, timezone

import steam_game as sg
import update_steam as upd
from test_validate_page import fixture
from validate_page import check_page

CST = timezone(timedelta(hours=8))
ICON = "https://shared.akamai.steamstatic.com/community_assets/images/apps/730/" + "a" * 40 + ".jpg"
META = {"appId": "730", "name": "Counter-Strike 2", "nameCn": "反恐精英 2", "dev": "Valve", "icon": ICON}
NOW = datetime(2026, 12, 29, 19, 40, tzinfo=CST)


def series(days=200, base=1000):
    end = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)
    out = []
    for n in range(days - 1, -1, -1):
        ts = int((end - timedelta(days=n)).timestamp() * 1000)
        out += [[ts, base + n * 10], [ts + 3600000, base + n * 10 + 50]]
    return out


class MetaTest(unittest.TestCase):
    def test_fetch_meta_prefers_chinese_name(self):
        def browse(app_id, language):
            return {"appid": int(app_id), "success": 1, "item_type": 0, "type": 0,
                    "name": "反恐精英：全球攻势" if language == "schinese" else "Counter-Strike 2",
                    "assets": {"community_icon": "b" * 40},
                    "basic_info": {"developers": [{"name": "Valve"}, {"name": "Hidden Path"}, {"name": "Third"}]}}

        meta = sg.fetch_meta("730", browse=browse)
        self.assertEqual(meta["nameCn"], "反恐精英：全球攻势")
        self.assertEqual(meta["name"], "Counter-Strike 2")
        self.assertEqual(meta["dev"], "Valve / Hidden Path")
        self.assertTrue(meta["icon"].endswith("/730/" + "b" * 40 + ".jpg"))

    def test_rejects_non_game_or_missing_icon(self):
        def not_game(app_id, language):
            return {"appid": int(app_id), "success": 1, "item_type": 1, "type": 0, "name": "x",
                    "assets": {"community_icon": "c" * 40}}

        def no_icon(app_id, language):
            return {"appid": int(app_id), "success": 1, "item_type": 0, "type": 0, "name": "x", "assets": {}}

        self.assertIsNone(sg.fetch_meta("730", browse=not_game))
        self.assertIsNone(sg.fetch_meta("730", browse=no_icon))

    def test_abbr_and_collision(self):
        self.assertEqual(sg.make_abbr("Counter-Strike 2", "", set()), "CS2")
        self.assertEqual(sg.make_abbr("Delta Force", "", set()), "DF")
        self.assertEqual(sg.make_abbr("Counter-Strike 2", "", {"CS2"}), "CS22")
        self.assertEqual(sg.make_abbr("", "测试游戏", set()), "测试")


class ApplyAddTest(unittest.TestCase):
    def test_adds_game_with_history(self):
        html, entry, status = sg.apply_add(fixture(), "730", META, series(days=366), NOW)
        self.assertEqual(status, "added")
        data, _ = check_page(html)
        games = data["STEAM"]["games"]
        self.assertEqual([g["appId"] for g in games], ["2507950", "2073620", "730"])
        added = games[2]
        self.assertEqual(added["abbr"], "CS2")
        self.assertEqual(added["icon"], ICON)
        self.assertEqual(len(added["daily"]), 7)
        self.assertEqual(len(added["history"]), 366)
        self.assertEqual(added["history"][0]["date"], "2025-12-29")
        self.assertEqual(added["history"][-1]["date"], "2026-12-29")
        self.assertTrue(upd.valid_counts(added))
        self.assertEqual([g.get("updatedAt") for g in games[:2]], ["2026-12-29T09:00"] * 2)
        self.assertEqual(data["STEAM"]["updatedAt"], "2026-12-29T19:40")
        self.assertEqual(games[0]["current"], 1)

    def test_duplicate_is_noop(self):
        html = fixture(extra_games=[{"appId": "730", "nameCn": "CS2", "current": 1, "peak24h": 2,
                                     "daily": [{"date": "2026-12-29", "peak": 2, "avg": 1, "n": 3}]}])
        same, entry, status = sg.apply_add(html, "730", META, series(), NOW)
        self.assertEqual(status, "exists")
        self.assertIsNone(entry)
        self.assertEqual(same, html)

    def test_limit_and_empty_series(self):
        many = [{"appId": str(900000 + n), "nameCn": "游戏%d" % n, "current": 1, "peak24h": 2,
                 "daily": [{"date": "2026-12-29", "peak": 2, "avg": 1, "n": 3}]} for n in range(8)]
        with self.assertRaises(ValueError):
            sg.apply_add(fixture(extra_games=many), "730", META, series(), NOW)  # 2 + 8 = 10，已达上限
        with self.assertRaises(ValueError):
            sg.apply_add(fixture(), "730", META, [], NOW)


class ApplyRemoveTest(unittest.TestCase):
    EXTRA = {"appId": "730", "nameCn": "CS2", "current": 1, "peak24h": 2,
             "daily": [{"date": "2026-12-29", "peak": 2, "avg": 1, "n": 3}]}

    def test_removes_game(self):
        html, removed, status = sg.apply_remove(fixture(extra_games=[self.EXTRA]), "730")
        self.assertEqual(status, "removed")
        self.assertEqual(removed["nameCn"], "CS2")
        data, _ = check_page(html)
        self.assertEqual([g["appId"] for g in data["STEAM"]["games"]], ["2507950", "2073620"])

    def test_missing_is_noop(self):
        html = fixture()
        same, removed, status = sg.apply_remove(html, "730")
        self.assertEqual(status, "missing")
        self.assertIsNone(removed)
        self.assertEqual(same, html)

    def test_cannot_remove_last_game(self):
        html = fixture()
        trimmed, _, _ = sg.apply_remove(html, "2073620")
        with self.assertRaises(ValueError):
            sg.apply_remove(trimmed, "2507950")


class UpdateSteamHistoryTest(unittest.TestCase):
    def test_valid_counts_history(self):
        rows = [{"date": "2026-12-%02d" % d, "peak": 20, "avg": 10, "n": 2} for d in range(1, 10)]
        game = {"appId": "1", "current": 5, "peak24h": 9, "daily": rows[:7], "history": rows}
        self.assertTrue(upd.valid_counts(game))
        for bad in ([dict(rows[0], date="2026-12-10"), rows[0]],      # 倒序
                    [dict(rows[0], avg=99)],                           # 均值大于峰值
                    [dict(rows[0], n=0)],                              # 无采样
                    [dict(rows[0], date="2026-02-30")]):               # 非法日期
            with self.subTest(bad=bad):
                self.assertFalse(upd.valid_counts(dict(game, history=bad)))


if __name__ == "__main__":
    unittest.main()
