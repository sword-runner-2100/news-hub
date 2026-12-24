"""离线回归测试。运行 python3 -B -m unittest discover -s scripts -p test_youtube_zh.py"""
import http.client
import io
import json
import sys
import tempfile
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update_youtube as update
import youtube_zh as zh


class TransportTests(unittest.TestCase):
    @patch.object(zh.time, "sleep")
    @patch("urllib.request.urlopen")
    def test_incomplete_response_and_multisegment_retry(self, urlopen, _sleep):
        body = json.dumps([[["包裹"], ["到了！"]]]).encode()
        urlopen.side_effect = [http.client.IncompleteRead(b"["), io.BytesIO(body)]
        self.assertEqual(zh.translate("Parcel arrived!", zh.time.monotonic() + 5), "包裹到了！")
        self.assertEqual(urlopen.call_count, 2)


class TranslationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cache = Path(tmp.name) / "cache.json"
        self.translate = partial(zh.translate_videos, cache_path=str(self.cache), workers=1)
        request = patch.object(zh, "request_zh")
        self.request = request.start()
        self.addCleanup(request.stop)
        delay = patch.object(zh.time, "sleep")
        delay.start()
        self.addCleanup(delay.stop)

    def test_languages_and_mixed_text(self):
        for text in ("Temuで買った高性能スマホ", "한국 상품 소개", "এই পণ্য কেমন",
                     "सामान आ गया", "எப்படி இருக்கிறது", "ምርቶች", "شراء الهدايا",
                     "开箱 This is the first item we ordered online"):
            with self.subTest(text=text):
                self.assertTrue(zh.needs_translation(text))
                self.assertFalse(zh.chinese(text))
        for text in ("", "💖✨", "12:34", "#temu @reviewer https://example.org/hello",
                     "我在 Temu 花了 50 欧元买了台 Mac mini"):
            with self.subTest(text=text):
                self.assertFalse(zh.needs_translation(text))

    def test_fields_deduplication_and_cache(self):
        translations = {"Unboxing": "开箱", "The lid": "盒盖", "First look": "初体验",
                        "Loved it": "很喜欢", "A good deal": "物有所值"}
        self.request.side_effect = translations.__getitem__
        video = dict(title="Unboxing", titleOriginal="Unboxing", channel="Host",
                     summary="Unboxing", aiSummary="A good deal",
                     summaryPoints=[dict(t="0:08", s="The lid")],
                     chapters=[dict(ts="0:20", name="First look")],
                     topComments=[dict(text="Loved it", likes=12, sent="pos")])
        self.assertEqual(self.translate([video]), 6)
        self.assertEqual(self.request.call_count, 5)
        self.assertEqual(video["titleOriginal"], "Unboxing")
        self.assertEqual(video["channel"], "Host")
        self.assertEqual(video["summaryPoints"], [dict(t="0:08", s="盒盖")])
        self.assertEqual(video["chapters"], [dict(ts="0:20", name="初体验")])
        self.assertEqual(video["topComments"], [dict(text="很喜欢", likes=12, sent="pos")])
        self.assertEqual(zh.pending([video]), [])
        self.assertEqual(self.translate([video]), 0)
        self.request.reset_mock()
        other = {"summary": "A good deal"}
        self.assertEqual(self.translate([other]), 1)
        self.assertEqual(other["summary"], "物有所值")
        self.request.assert_not_called()

    def test_retries_then_keeps_source_for_next_run(self):
        source = "A wooden box"
        video = {"summary": source}
        self.cache.write_text(json.dumps({source: "Still English"}), encoding="utf-8")
        self.request.side_effect = [TimeoutError(), source, "一个木盒"]
        self.assertEqual(self.translate([video]), 0)
        self.assertEqual(self.request.call_count, 2)
        self.assertEqual(video["summary"], source)
        self.assertEqual(self.translate([video]), 1)
        self.assertEqual(video["summary"], "一个木盒")
        self.assertEqual(self.request.call_count, 3)

    def test_brand_placeholder_fallback(self):
        self.request.side_effect = ["丢失了品牌名", "我的 Temu 包裹"]
        video = {"title": "My Temu parcel"}
        self.assertEqual(self.translate([video]), 1)
        self.assertEqual(self.request.call_args.args, ("My Temu parcel",))
        self.assertEqual(video["title"], "我的 Temu 包裹")

    def test_expired_budget_still_uses_cache(self):
        self.cache.write_text('{"First": "第一"}', encoding="utf-8")
        video = {"title": "First", "summary": "Second"}
        self.assertEqual(self.translate([video], budget=0), 1)
        self.assertEqual(video, {"title": "第一", "summary": "Second"})
        self.request.assert_not_called()


class MergeTests(unittest.TestCase):
    def test_same_source_refresh_preserves_chinese(self):
        old = dict(title="开箱", titleOriginal="Unboxing", summary="木盒开箱",
                   summarySource="description", views=9)
        for summary in ("A wooden box", ""):
            new = dict(title="Unboxing", titleOriginal="Unboxing", summary=summary,
                       summarySource="description", views=19)
            update.carry_summary(old, new)
            self.assertEqual(new, dict(old, views=19))
        renamed = dict(title="New title", titleOriginal="New title", summary="新内容")
        update.carry_summary(old, renamed)
        self.assertEqual(renamed["title"], "New title")
        self.assertEqual(renamed["summary"], "新内容")

    def test_polished_copy_survives_retranslation_until_source_changes(self):
        old = dict(title="购物翻车", titleOriginal="Temu fails", summary="购物体验分享",
                   descriptionKey=zh.description_key("Shopping review"), summarySource="description")
        new = dict(old, title="Temu 失败了", summary="购物审查")
        update.carry_summary(old, new)
        self.assertEqual(new, old)
        new.update(titleOriginal="Unboxing", title="开箱", summary="新简介",
                   descriptionKey=zh.description_key("New description"))
        update.carry_summary(old, new)
        self.assertEqual((new["title"], new["summary"]), ("开箱", "新简介"))

    def test_ai_then_transcript_then_description(self):
        ai = dict(summarySource="ai", aiSummary="字幕总结")
        points = dict(summarySource="transcript", summaryPoints=[dict(t="0:12", s="第一句")])
        desc = dict(summarySource="description", summary="视频简介")
        foreign = dict(summarySource="transcript", summaryPoints=[dict(t="0:12", s="First")])
        for better, worse in ((ai, points), (ai, desc), (points, desc),
                              (points, foreign), (desc, foreign)):
            with self.subTest(better=better, worse=worse):
                new = worse.copy()
                update.carry_summary(better, new)
                self.assertEqual(new, better)
                new = better.copy()
                update.carry_summary(worse, new)
                self.assertEqual(new, better)

    def test_script_safe_json_and_balanced_object(self):
        data = {"title": '结束 } " \\ </script>\n{ {', "text": "中文 <b> & '💫"}
        literal = update.inline_json(data)
        self.assertNotIn("<", literal)
        block = "const YOUTUBE_DATA = " + literal + "; const other = {};"
        i, j = update.balanced_object(block, "YOUTUBE_DATA")
        self.assertEqual(update.eval_js_object(block[i:j]), data)

    def test_merge_backfills_history_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "index.html"
            feed = Path(tmp) / "videos.json"
            today = update.datetime.now(update.CST).date().isoformat()
            history = dict(videoId="old", fetchedAt=today, title="历史", summary="Old description")
            prefix, suffix = "新闻\n" + update.START_MARK, update.END_MARK + "\n游戏"
            page.write_text(prefix + "const YOUTUBE_DATA = " +
                            json.dumps({"videos": [history]}) + ";" + suffix, encoding="utf-8")
            incoming = dict(videoId="new", title="New arrival", views=10, transcriptText="private")
            feed.write_text(json.dumps({"videos": [incoming]}), encoding="utf-8")
            translate = partial(zh.translate_videos, cache_path=str(Path(tmp) / "cache.json"))
            answers = {"Old description": "旧简介", "New arrival": "新品到货"}
            with patch.object(update, "HTML_PATH", str(page)), \
                    patch.object(update, "translate_videos", translate), \
                    patch.object(zh, "request_zh", side_effect=answers.__getitem__) as request, \
                    patch.object(update, "backup") as backup, \
                    patch.object(sys, "argv", ["update_youtube.py", "--file", str(feed)]):
                update.main()
                first = page.read_text(encoding="utf-8")
                self.assertTrue(first.startswith(prefix) and first.endswith(suffix))
                i, j = update.balanced_object(first, "YOUTUBE_DATA")
                latest, prior = update.eval_js_object(first[i:j])["videos"]
                self.assertEqual(prior["summary"], "旧简介")
                self.assertEqual(latest["titleOriginal"], "New arrival")
                self.assertEqual(latest["title"], "新品到货")
                self.assertNotIn("transcriptText", latest)
                request.reset_mock()
                update.main()
                self.assertEqual(page.read_text(encoding="utf-8"), first)
                request.assert_not_called()
                backup.assert_called_once()


if __name__ == "__main__":
    unittest.main()
