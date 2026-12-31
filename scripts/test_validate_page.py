"""离线模拟每个来源的成功、超时前破坏数据和跨区修改，始终只用临时目录。"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from page_io import inline_json
from refresh_source import refresh
from validate_page import check_page


def fixture(extra_games=None, catalog=None):
    stamp = "2026-12-29T09:00"
    news = [{"id": "a", "title": "括号 ]; } 与 </script>", "date": stamp[:10],
             "topic": "temu", "url": "https://example.org/a"}]
    games = [{"appId": key, "nameCn": "游戏", "current": 1, "peak24h": 2,
              "daily": [{"date": stamp[:10], "peak": 2, "avg": 1, "n": 3}]}
             for key in ["2507950", "2073620"]]
    if extra_games:
        games = games + list(extra_games)
    videos = [{"videoId": "abcdefghijk", "title": "视频", "fetchedAt": stamp[:10], "coverZh": []}]
    parts = {"SEED": news, "STEAM": {"updatedAt": stamp, "games": games},
             "YOUTUBE": {"updatedAt": stamp, "videos": videos}}
    html = "<html><script>"
    for tag, data in parts.items():
        html += f"/* <<<{tag}_DATA_START>>> */const {tag}_DATA = {inline_json(data)};"
        if tag == "SEED":
            html += f'const DATA_VERSION = "{stamp}";'
        html += f"/* <<<{tag}_DATA_END>>> */"
    if catalog is not None:
        html += ("/* <<<STEAM_CATALOG_START>>> */const STEAM_CATALOG = "
                 + inline_json(catalog) + ";\n/* <<<STEAM_CATALOG_END>>> */")
    return html + "</script></html>"


class ValidatePageTest(unittest.TestCase):
    def test_current_page(self):
        check_page((Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8"))

    def test_escaped_titles(self):
        data, _ = check_page(fixture())
        self.assertIn("]; } 与 </script>", data["SEED"][0]["title"])

    def test_extra_games_and_catalog(self):
        icon = "https://shared.akamai.steamstatic.com/community_assets/images/apps/730/" + "a" * 40 + ".jpg"
        extra = {"appId": "730", "nameCn": "Counter-Strike 2", "current": 5, "peak24h": 8, "icon": icon,
                 "daily": [{"date": "2026-12-29", "peak": 8, "avg": 5, "n": 3}]}
        data, _ = check_page(fixture(extra_games=[extra], catalog=[[730, "Counter-Strike 2", "", "Valve", "a" * 40]]))
        self.assertEqual([g["appId"] for g in data["STEAM"]["games"]], ["2507950", "2073620", "730"])
        for bad_extra in ([dict(extra, appId="2507950")],          # 重复 AppID
                          [dict(extra, icon="javascript:alert(1)")],  # 非 https 图标
                          [dict(extra, appId="abc")]):               # 非数字 AppID
            with self.subTest(extra=bad_extra):
                with self.assertRaises(ValueError):
                    check_page(fixture(extra_games=bad_extra))
        for bad_catalog in ([[730, "x", "", "", "nothex"]],
                            [[730, "a", "", "", "a" * 40], [730, "b", "", "", "b" * 40]],
                            []):
            with self.subTest(catalog=bad_catalog):
                with self.assertRaises(ValueError):
                    check_page(fixture(catalog=bad_catalog))
        # 可选的历史序列：合法时通过，倒序 / 非整数 / 空 avg 时拒绝
        good_hist = [{"date": "2026-12-2%d" % d, "peak": 10, "avg": 5, "n": 1} for d in (7, 8, 9)]
        check_page(fixture(extra_games=[dict(extra, history=good_hist)]))
        for bad_hist in (list(reversed(good_hist)),
                         [dict(good_hist[0], peak="10")],
                         [dict(good_hist[0], avg=20)]):
            with self.subTest(history=bad_hist):
                with self.assertRaises(ValueError):
                    check_page(fixture(extra_games=[dict(extra, history=bad_hist)]))

    def test_split_data_scripts(self):
        html = fixture()
        start = html.index("/* <<<YOUTUBE_DATA_START>>> */")
        end = html.index("/* <<<YOUTUBE_DATA_END>>> */") + len("/* <<<YOUTUBE_DATA_END>>> */")
        video = html[start:end]
        rest = html[:start] + html[end:]
        split = rest.replace("</script></html>", "</script><script>" + video + "</script></html>")
        data, scripts = check_page(split)
        self.assertEqual(data["YOUTUBE"]["videos"][0]["videoId"], "abcdefghijk")
        self.assertEqual(len(scripts), 2)
        cut = video.index("const YOUTUBE_DATA")
        across = rest.replace("</script></html>",
                              "</script><script>" + video[:cut] + "</script><script>" + video[cut:] + "</script></html>")
        with self.assertRaises(ValueError):
            check_page(across)

    def test_invalid_page(self):
        for old, new in [
            ("/* <<<SEED_DATA_END>>> */", ""),
            ("</html>", "/* <<<STEAM_DATA_END>>> */</html>"),
            ("2026-12-29T09:00", "2026-02-30T09:00"),
            ("const DATA_VERSION", "run();const DATA_VERSION"),
            ("https://", "javascript:"),
            (r"\u003c/script>", "</script>"),
            ('"current":1', '"current":NaN'),
            ('"current":1', '"current":1e999'),
            ('"current":1', '"current":-1'),
            ("2507950", "2073620"),
            ("abcdefghijk", "bad-id"),
            ('"coverZh":[]', '"coverZh":[null]'),
            ("</script>", ""),
        ]:
            with self.subTest(old=old, new=new):
                altered = fixture().replace(old, new)
                self.assertNotEqual(fixture(), altered)
                with self.assertRaises(ValueError):
                    check_page(altered)


class RefreshTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "scripts").mkdir()
        (self.root / "inbox").mkdir()
        self.index = self.root / "index.html"
        self.digest = self.root / "inbox" / "added.json"
        self.index.write_text(fixture(), encoding="utf-8")
        self.digest.write_text('{"items":[]}', encoding="utf-8")

    def run_fake(self, script, content, added='{"items":[]}', fail=False):
        def simulate(cmd, *, cwd, check):
            self.assertNotEqual(cwd, self.root)
            (cwd / "index.html").write_text(content, encoding="utf-8")
            if script in ("fetch_news.py", "fetch_linkedin.py"):
                (cwd / "inbox" / "added.json").write_text(added, encoding="utf-8")
            if fail:
                raise subprocess.CalledProcessError(1, cmd)
        with patch("refresh_source.subprocess.run", side_effect=simulate):
            return refresh(self.root, "scripts/" + script, [])

    def test_only_own_valid_changes_applied(self):
        news = fixture().replace("括号", "新闻")
        with self.assertRaises(ValueError):
            self.run_fake("fetch_steam.py", news)
        with self.assertRaises(ValueError):
            self.run_fake("fetch_youtube.py", fixture().replace("abcdefghijk", "bad"))
        self.assertEqual(fixture(), self.index.read_text(encoding="utf-8"))
        steam = fixture().replace('"current":1', '"current":2')
        self.assertEqual("已更新", self.run_fake("fetch_steam.py", steam))
        self.assertEqual("无变化", self.run_fake("fetch_steam.py", steam))
        self.assertEqual(steam, self.index.read_text(encoding="utf-8"))

    def test_bad_linkedin_keeps_news_and_digest(self):
        changed = fixture().replace("括号", "新闻")
        news = check_page(changed)[0]["SEED"]
        batch = json.dumps({"items": news})
        self.run_fake("fetch_news.py", changed, batch)
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_fake("fetch_linkedin.py", "不完整", fail=True)
        with self.assertRaises(ValueError):
            self.run_fake("fetch_linkedin.py", fixture(), batch)
        self.assertEqual(changed, self.index.read_text(encoding="utf-8"))
        self.assertEqual(batch, self.digest.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
