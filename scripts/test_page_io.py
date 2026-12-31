"""在临时目录中模拟无网刷新、写入中断、无效数据和页面并发修改。"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import page_io as files
import update_news as news
import update_steam as steam
import update_youtube as youtube


TRICKY = '标题 } ]; "路径\\1\\引用" \n</sCrIpT>\u2028\u2029 /* <<<SEED_DATA_END>>> */'


def sample(name, data):
    version = 'const DATA_VERSION = "2026-01-01T12:00";' if name == "SEED" else ""
    return (f"前文/* <<<{name}_DATA_START>>> */\n"
            f"const {name}_DATA = {files.inline_json(data)};\n{version}\n"
            f"/* <<<{name}_DATA_END>>> */后文")


class WriteTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.page = self.root / "index.html"
        self.digest = self.root / "inbox" / "added.json"
        self.backups = self.root / "backups"

    def run_update(self, module, payload, *args):
        feed = self.root / "feed.json"
        feed.write_text(json.dumps(payload), encoding="utf-8")
        with patch.multiple(module, HTML_PATH=str(self.page), ROOT=str(self.root),
                            BACKUP_DIR=str(self.backups)), \
                patch.object(sys, "argv", [module.__name__, "--file", str(feed), *args]), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            module.main()
        return self.page.read_text(encoding="utf-8")

    def test_stale_snapshot_never_overwrites_newer_page(self):
        self.page.write_text("新版本", encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "发生变化"):
            files.save_page(self.page, "旧版本", "覆盖")
        self.assertEqual(self.page.read_text(encoding="utf-8"), "新版本")

    def test_interrupted_write_preserves_page_and_does_not_announce(self):
        original = sample("SEED", [])
        self.page.write_text(original, encoding="utf-8")
        with patch.object(files.os, "replace", side_effect=OSError("磁盘空间不足")):
            with self.assertRaises(OSError):
                self.run_update(news, [{"title": "Temu " + TRICKY, "topic": "temu"}])
        self.assertEqual(self.page.read_text(encoding="utf-8"), original)
        self.assertEqual(list(self.root.glob("*.tmp")), [])
        self.assertFalse(self.digest.exists())

    def test_news_round_trip_and_same_day_official_update(self):
        self.page.write_text(sample("SEED", []), encoding="utf-8")
        self.page.chmod(0o640)
        row = {"title": "Temu " + TRICKY, "topic": "temu", "url": "https://example.org/1"}
        html = self.run_update(news, [row])
        self.assertNotIn("</script>", html.lower())
        self.assertEqual(files.read_seed(html)[0][0]["title"], "Temu " + TRICKY)
        self.assertEqual(self.page.stat().st_mode & 0o777, 0o640)
        self.assertEqual(html, self.run_update(news, [row]))
        second = dict(row, cat="官方", url="https://example.org/2")
        html = self.run_update(news, [second])
        self.assertEqual(len(files.read_seed(html)[0]), 2)
        self.assertEqual(len(list(self.backups.glob("index-*.html"))), 2)
        self.assertEqual(json.loads(self.digest.read_text(encoding="utf-8"))["items"],
                         files.read_seed(html)[0])

    def test_low_quality_news_is_rejected_before_write(self):
        self.page.write_text(sample("SEED", []), encoding="utf-8")
        bad = [
            {"title": "版本 27.0.02 - 补丁说明文章", "topic": "ubisoft", "source": "Ubisoft"},
            {"title": "Voya Investment 的 Reinhard：标普 500 指数 2027 年可能达到 8,000 点",
             "topic": "temu", "source": "CNBC"},
        ]
        with self.assertRaises(SystemExit):
            self.run_update(news, bad)
        self.assertEqual(files.read_seed(self.page.read_text(encoding="utf-8"))[0], [])
        good = {"title": "Temu 工具托盘测试", "topic": "temu", "source": "Bing News",
                "summary": "John Malecki 开箱并对比了大品牌工具。", "url": "https://example.org/good"}
        html = self.run_update(news, bad + [good])
        rows = files.read_seed(html)[0]
        self.assertEqual([r["title"] for r in rows], ["Temu 工具托盘测试"])

    def test_bad_news_does_not_trigger_cleanup(self):
        old = dict(title="历史新闻", topic="temu", id="1", date="2019-10-10")
        original = sample("SEED", [old])
        self.page.write_text(original, encoding="utf-8")
        for row in [dict(old, date="2026-02-30"), dict(old, date=news.today(), url="data:,abc"),
                    dict(old, date=news.today(), title=[]), old]:
            with self.subTest(row=row), self.assertRaises(SystemExit):
                self.run_update(news, [row])
        self.assertEqual(self.page.read_text(encoding="utf-8"), original)
        self.assertFalse(self.digest.exists())

    def test_steam_partial_update_and_bad_counts(self):
        original = sample("STEAM", {"games": [dict(appId="1", current=5, name=TRICKY),
                                              dict(appId="2", current=6)]})
        self.page.write_text(original, encoding="utf-8")
        for invalid in ({"current": -1}, {"peak24h": True}, {"daily": [{"date": "bad"}]}):
            with self.subTest(invalid=invalid), self.assertRaises(SystemExit):
                self.run_update(steam, {"games": [dict(invalid, appId="1")]})
        self.assertEqual(self.page.read_text(encoding="utf-8"), original)
        payload = {"games": [dict(appId="1", current=4)]}
        html = self.run_update(steam, payload)
        self.assertNotIn("</script>", html.lower())
        games = files.read_block(html, "STEAM_DATA")[0]["games"]
        self.assertEqual(games[0]["name"], TRICKY)
        self.assertEqual([g["current"] for g in games], [4, 6])
        self.assertEqual(html, self.run_update(steam, payload))

    def test_steam_keeps_previous_time_for_missing_game(self):
        old = "2026-12-28T22:29"
        data = {"updatedAt": old, "games": [dict(appId="1", current=5), dict(appId="2", current=6)]}
        self.page.write_text(sample("STEAM", data), encoding="utf-8")
        for count in [7, 8]:
            html = self.run_update(steam, {"games": [dict(appId="1", current=count)]})
            second = files.read_block(html, "STEAM_DATA")[0]["games"][1]
            self.assertEqual(second.get("updatedAt"), old)
        html = self.run_update(steam, {"games": [dict(appId="1", current=1), dict(appId="2", current=2)]})
        self.assertFalse(any("updatedAt" in g for g in files.read_block(html, "STEAM_DATA")[0]["games"]))

    def test_invalid_video_input_cannot_prune_history(self):
        old = dict(videoId="a", title="原视频", fetchedAt="2020-01-01")
        original = sample("YOUTUBE", {"videos": [old]})
        self.page.write_text(original, encoding="utf-8")
        for rows in ([{}], [old, old], [dict(old, exclude="false")], [dict(old, topComments={})]):
            with self.subTest(rows=rows), self.assertRaises(SystemExit):
                self.run_update(youtube, {"videos": rows}, "--no-translate")
        self.assertEqual(self.page.read_text(encoding="utf-8"), original)

    def test_returning_video_survives_expiry_with_review(self):
        old_date = (date.fromisoformat(news.today()) - timedelta(days=20)).isoformat()
        old = dict(videoId="a", title="开箱", fetchedAt=old_date, views=100,
                   intro="人工总结", briefSource="transcript",
                   summary={"basis": "transcript", "basisText": "依据：字幕", "coverage": "覆盖",
                            "sections": [{"label": "过程", "text": "人工分点"}], "timeline": []},
                   discussion=[{"topic": "主题", "points": [{"s": "评论提炼"}]}],
                   tendency={"label": "中性", "reason": "理由", "scope": "样本 5 条"},
                   comments=[{"text": "人工评论内容", "likes": 2}])
        self.page.write_text(sample("YOUTUBE", {"videos": [old]}), encoding="utf-8")
        html = self.run_update(youtube, {"videos": [dict(videoId="a", title="开箱",
                                                          intro="Auto draft", briefAuto=True)]},
                               "--no-translate")
        videos = files.read_block(html, "YOUTUBE_DATA")[0]["videos"]
        self.assertEqual(len(videos), 1)
        self.assertEqual(videos[0]["intro"], old["intro"])
        self.assertEqual(videos[0]["summary"], old["summary"])
        self.assertEqual(videos[0]["discussion"], old["discussion"])
        self.assertEqual(videos[0]["tendency"]["label"], old["tendency"]["label"])
        self.assertEqual(videos[0]["tendency"]["reason"], old["tendency"]["reason"])
        self.assertIn("纳入分析的观众样本", videos[0]["tendency"]["scope"])
        self.assertEqual(videos[0]["comments"], old["comments"])
        self.assertEqual(videos[0]["fetchedAt"], news.today())
        self.assertEqual(videos[0]["views"], 100)

    def test_ambiguous_markers_or_unexpected_statements_fail(self):
        good = sample("SEED", [dict(title=TRICKY)])
        for invalid in (good + news.START_MARK, good + news.END_MARK,
                        good.replace(news.END_MARK, "other();" + news.END_MARK)):
            with self.assertRaises(ValueError):
                files.read_seed(invalid)
        for token in ("Infinity", "-Infinity", "NaN", "1e999"):
            with self.assertRaises(ValueError):
                files.eval_js_object('{"views":' + token + '}')


if __name__ == "__main__":
    unittest.main()
