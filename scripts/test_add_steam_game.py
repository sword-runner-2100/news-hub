"""离线验证「添加游戏」脚本：事件校验、元数据解析、追加写入与幂等/上限保护。"""
import unittest
from datetime import datetime, timedelta, timezone

import add_steam_game as add
import fetch_steam
from test_validate_page import fixture
from validate_page import check_page

CST = timezone(timedelta(hours=8))
ICON = "https://shared.akamai.steamstatic.com/community_assets/images/apps/730/" + "a" * 40 + ".jpg"
META = {"appId": "730", "name": "Counter-Strike 2", "nameCn": "Counter-Strike 2", "dev": "Valve", "icon": ICON}
NOW = datetime(2026, 12, 29, 18, 30, tzinfo=CST)


def series(days=7, base=1000):
    """按 UTC 正午逐日生成采样，足够 summarize 得到完整 7 天。"""
    end = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)
    out = []
    for n in range(days - 1, -1, -1):
        ts = int((end - timedelta(days=n)).timestamp() * 1000)
        out += [[ts, base + n * 10], [ts + 3600000, base + n * 10 + 50]]
    return out


class IssueEventTest(unittest.TestCase):
    def event(self, login="sword-runner-2100", title="[添加游戏] Counter-Strike 2（AppID 730）",
              body="<!-- steam-appid: 730 -->\n添加"):
        return {"repository": {"owner": {"login": "sword-runner-2100"}},
                "issue": {"number": 12, "title": title, "body": body, "user": {"login": login}}}

    def test_owner_issue_with_marker(self):
        appid, info = add.parse_issue(self.event())
        self.assertEqual(appid, "730")
        self.assertEqual(info["number"], 12)

    def test_ignores_other_users_and_titles(self):
        self.assertIsNone(add.parse_issue(self.event(login="someone-else")))
        self.assertIsNone(add.parse_issue(self.event(title="随便聊聊")))
        self.assertIsNone(add.parse_issue(self.event(body="没有标记", title="[添加游戏] 某游戏")))

    def test_falls_back_to_appid_in_text(self):
        appid, _ = add.parse_issue(self.event(body="AppID 570", title="[添加游戏] Dota 2"))
        self.assertEqual(appid, "570")


class MetaTest(unittest.TestCase):
    def test_fetch_meta_prefers_chinese_name(self):
        def browse(app_id, language):
            return {"appid": int(app_id), "success": 1, "item_type": 0, "type": 0,
                    "name": "反恐精英：全球攻势" if language == "schinese" else "Counter-Strike 2",
                    "assets": {"community_icon": "b" * 40},
                    "basic_info": {"developers": [{"name": "Valve"}, {"name": "Hidden Path"}, {"name": "Third"}]}}

        meta = add.fetch_meta("730", browse=browse)
        self.assertEqual(meta["nameCn"], "反恐精英：全球攻势")
        self.assertEqual(meta["name"], "Counter-Strike 2")
        self.assertEqual(meta["dev"], "Valve / Hidden Path")
        self.assertTrue(meta["icon"].endswith("/730/" + "b" * 40 + ".jpg"))

    def test_rejects_non_game_or_missing_icon(self):
        def not_game(app_id, language):
            return {"appid": int(app_id), "success": 1, "item_type": 1, "type": 0, "name": "x",
                    "assets": {"community_icon": "c" * 40}}

        def no_icon(app_id, language):
            return {"appid": int(app_id), "success": 1, "item_type": 0, "type": 0, "name": "x",
                    "assets": {}}

        self.assertIsNone(add.fetch_meta("730", browse=not_game))
        self.assertIsNone(add.fetch_meta("730", browse=no_icon))

    def test_abbr_and_collision(self):
        self.assertEqual(add.make_abbr("Counter-Strike 2", "", set()), "CS2")
        self.assertEqual(add.make_abbr("Delta Force", "", set()), "DF")
        self.assertEqual(add.make_abbr("Counter-Strike 2", "", {"CS2"}), "CS22")
        self.assertEqual(add.make_abbr("", "测试游戏", set()), "测试")


class ApplyGameTest(unittest.TestCase):
    def test_appends_game_and_marks_old_times(self):
        html, entry, status = add.apply_game(fixture(), "730", META, series(), NOW)
        self.assertEqual(status, "added")
        data, _ = check_page(html)
        games = data["STEAM"]["games"]
        self.assertEqual([g["appId"] for g in games], ["2507950", "2073620", "730"])
        self.assertEqual(games[2]["abbr"], "CS2")
        self.assertEqual(games[2]["icon"], ICON)
        self.assertEqual(games[2]["current"], 1050)
        self.assertEqual(len(games[2]["daily"]), 7)
        self.assertEqual([g.get("updatedAt") for g in games[:2]], ["2026-12-29T09:00"] * 2)
        self.assertEqual(data["STEAM"]["updatedAt"], "2026-12-29T18:30")
        # 原有两款游戏的数据不被改动
        self.assertEqual(games[0]["current"], 1)

    def test_duplicate_is_noop(self):
        html = fixture(extra_games=[{"appId": "730", "nameCn": "Counter-Strike 2", "current": 1, "peak24h": 2,
                                     "daily": [{"date": "2026-12-29", "peak": 2, "avg": 1, "n": 3}]}])
        same, entry, status = add.apply_game(html, "730", META, series(), NOW)
        self.assertEqual(status, "duplicate")
        self.assertIsNone(entry)
        self.assertEqual(same, html)

    def test_limit_and_empty_series(self):
        many = [{"appId": str(900000 + n), "nameCn": "游戏%d" % n, "current": 1, "peak24h": 2,
                 "daily": [{"date": "2026-12-29", "peak": 2, "avg": 1, "n": 3}]} for n in range(6)]
        with self.assertRaises(ValueError):
            add.apply_game(fixture(extra_games=many), "730", META, series(), NOW)  # 2 + 6 = 8，已达上限
        with self.assertRaises(ValueError):
            add.apply_game(fixture(), "730", META, [], NOW)


class FetchSteamListTest(unittest.TestCase):
    def test_load_apps_reads_page_without_network(self):
        html = fixture(extra_games=[{"appId": "730", "name": "Counter-Strike 2", "nameCn": "CS2", "abbr": "CS2",
                                     "dev": "Valve", "icon": ICON, "current": 1, "peak24h": 2,
                                     "daily": [{"date": "2026-12-29", "peak": 2, "avg": 1, "n": 3}]}])
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "index.html"
            page.write_text(html, encoding="utf-8")
            apps = fetch_steam.load_apps(str(page))
        self.assertEqual([a["appId"] for a in apps], ["2507950", "2073620", "730"])
        self.assertEqual(apps[2]["icon"], ICON)

    def test_load_apps_falls_back(self):
        apps = fetch_steam.load_apps("/nonexistent/index.html")
        self.assertEqual([a["appId"] for a in apps], ["2507950", "2073620"])


if __name__ == "__main__":
    unittest.main()
