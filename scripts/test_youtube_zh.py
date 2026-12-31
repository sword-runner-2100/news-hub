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
                     intro="Unboxing", briefPoints=[dict(s="The lid")],
                     discussion=[dict(s="First look")], aiSummary="A good deal",
                     topComments=[dict(text="Loved it", likes=12)])
        self.assertEqual(self.translate([video]), 6)
        self.assertEqual(self.request.call_count, 5)
        self.assertEqual(video["titleOriginal"], "Unboxing")
        self.assertEqual(video["channel"], "Host")
        self.assertEqual(video["intro"], "开箱")
        self.assertEqual(video["briefPoints"], [dict(s="盒盖")])
        self.assertEqual(video["discussion"], [dict(s="初体验")])
        self.assertEqual(video["topComments"], [dict(text="很喜欢", likes=12)])
        self.assertEqual(zh.pending([video]), [])
        self.assertEqual(self.translate([video]), 0)
        self.request.reset_mock()
        other = {"intro": "A good deal"}
        self.assertEqual(self.translate([other]), 1)
        self.assertEqual(other["intro"], "物有所值")
        self.request.assert_not_called()

    def test_retries_then_keeps_source_for_next_run(self):
        source = "A wooden box"
        video = {"intro": source}
        self.cache.write_text(json.dumps({source: "Still English"}), encoding="utf-8")
        self.request.side_effect = [TimeoutError(), source, "一个木盒"]
        self.assertEqual(self.translate([video]), 0)
        self.assertEqual(self.request.call_count, 2)
        self.assertEqual(video["intro"], source)
        self.assertEqual(self.translate([video]), 1)
        self.assertEqual(video["intro"], "一个木盒")
        self.assertEqual(self.request.call_count, 3)

    def test_comment_translation_marks_uncertain_when_numbers_differ(self):
        video = {"comments": [{"text": "I paid 20 dollars", "orig": "I paid 20 dollars", "likes": 3}]}
        self.request.side_effect = ["我付了 30 美元"]
        self.assertEqual(self.translate([video]), 1)
        self.assertEqual(video["comments"][0]["text"], "我付了 30 美元")
        self.assertEqual(video["comments"][0]["orig"], "I paid 20 dollars")
        self.assertTrue(video["comments"][0]["uncertain"])

    def test_brand_placeholder_fallback(self):
        self.request.side_effect = ["丢失了品牌名", "我的 Temu 包裹"]
        video = {"title": "My Temu parcel"}
        self.assertEqual(self.translate([video]), 1)
        self.assertEqual(self.request.call_args.args, ("My Temu parcel",))
        self.assertEqual(video["title"], "我的 Temu 包裹")

    def test_expired_budget_still_uses_cache(self):
        self.cache.write_text('{"First": "第一"}', encoding="utf-8")
        video = {"title": "First", "intro": "Second"}
        self.assertEqual(self.translate([video], budget=0), 1)
        self.assertEqual(video, {"title": "第一", "intro": "Second"})
        self.request.assert_not_called()


class MergeTests(unittest.TestCase):
    def curated(self):
        return dict(title="开箱", titleOriginal="Unboxing", intro="旧导语",
                    summary={"basis": "transcript", "basisText": "依据：字幕", "coverage": "覆盖",
                             "sections": [{"label": "过程", "text": "旧分点"}],
                             "timeline": [{"t": "0:10", "s": "旧片段"}]},
                    briefSource="transcript",
                    discussion=[{"topic": "主题", "points": [{"s": "旧讨论"}]}],
                    tendency={"label": "分歧", "reason": "旧理由", "scope": "旧样本"},
                    comments=[dict(text="旧热评内容", likes=3)],
                    commentStats={"total": 10, "fetched": 8, "valid": 1, "replies": 0, "reactions": 0},
                    views=9)

    def test_auto_draft_keeps_curated_brief(self):
        old = self.curated()
        new = dict(title="Unboxing", titleOriginal="Unboxing", intro="New draft",
                   summary={"basis": "description", "basisText": "draft", "coverage": "draft",
                            "sections": [{"label": "x", "text": "draft"}], "timeline": []},
                   briefSource="description", discussion=[], tendency={"label": "中性", "reason": "r", "scope": "s"},
                   comments=[dict(text="New comment", likes=9)], briefAuto=True, views=19)
        update.carry_summary(old, new)
        self.assertEqual(new["intro"], "旧导语")
        self.assertEqual(new["summary"], old["summary"])
        self.assertEqual(new["discussion"], old["discussion"])
        self.assertEqual(new["tendency"], old["tendency"])
        self.assertEqual(new["comments"], old["comments"])
        self.assertEqual(new["briefSource"], "transcript")
        self.assertEqual(new["views"], 19)
        self.assertNotIn("briefAuto", new)
        self.assertEqual(new["title"], "开箱")

    def test_hand_curated_incoming_wins_and_unrelated_title_does_not_inherit(self):
        old = self.curated()
        new = dict(title="Temu 失败了", titleOriginal="Unboxing", intro="人工改稿",
                   summary={"basis": "curated", "basisText": "b", "coverage": "c",
                            "sections": [{"label": "x", "text": "新分点"}], "timeline": []},
                   briefSource="curated", discussion=[{"topic": "主题", "points": [{"s": "新讨论"}]}],
                   tendency={"label": "中性", "reason": "r", "scope": "s"}, views=19)
        update.carry_summary(old, new)
        self.assertEqual(new["intro"], "人工改稿")
        self.assertEqual(new["summary"]["sections"], [{"label": "x", "text": "新分点"}])
        self.assertEqual(new["discussion"][0]["points"], [{"s": "新讨论"}])
        plain_new = dict(title="Unboxing", titleOriginal="Unboxing", intro="Auto", briefAuto=True)
        update.carry_summary({}, plain_new)
        self.assertEqual(plain_new["intro"], "Auto")

    def test_update_entry_cleans_legacy_and_adds_new_id_discussion(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "index.html"
            feed = Path(tmp) / "videos.json"
            today = update.datetime.now(update.CST).date().isoformat()
            legacy = dict(videoId="legacy00001", fetchedAt=today, title="旧条目",
                          feedback=dict(pos=1, take="旧反馈"), sampled=5, sentiment={},
                          themes=[], commentSummary="偏正面", summary="旧简介",
                          summarySource="description", topComments=[dict(text="旧热评内容", likes=2, sent="pos")])
            curated = dict(videoId="curated0001", fetchedAt=today, title="整理条目",
                           intro="整理后的导语",
                           summary={"basis": "transcript", "basisText": "依据：字幕", "coverage": "覆盖",
                                    "sections": [{"label": "过程", "text": "整理后的分点"}], "timeline": []},
                           briefSource="transcript",
                           discussion=[{"topic": "主题", "points": [{"s": "整理后的讨论"}]}],
                           tendency={"label": "中性", "reason": "理由", "scope": "样本"},
                           comments=[dict(text="整理后的热评内容", likes=3)])
            prefix, suffix = "新闻\n" + update.START_MARK, update.END_MARK + "\n游戏"
            page.write_text(prefix + "const YOUTUBE_DATA = " +
                            json.dumps({"videos": [legacy, curated]}, ensure_ascii=False) + ";" + suffix,
                            encoding="utf-8")
            incoming = [
                dict(videoId="curated0001", title="整理条目", intro="新的自动草稿",
                     summary={"basis": "description", "basisText": "d", "coverage": "d",
                              "sections": [{"label": "x", "text": "草稿"}], "timeline": []},
                     briefSource="description", discussion=[], briefAuto=True,
                     tendency={"label": "中性", "reason": "draft", "scope": "draft"},
                     comments=[dict(text="草稿热评内容", likes=9)]),
                dict(videoId="brandnew0001", title="全新条目", intro="全新导语",
                     summary={"basis": "transcript", "basisText": "依据：字幕", "coverage": "覆盖",
                              "sections": [{"label": "细节", "text": "全新分点"}], "timeline": []},
                     briefSource="transcript",
                     discussion=[{"topic": "价格与尺寸", "points": [{"s": "有观众说价格便宜但尺码偏小。"}]}],
                     tendency={"label": "中性", "reason": "评论较少", "scope": "有效评论 1 条"},
                     comments=[dict(text="有观众说价格便宜但尺码偏小。", likes=4)], views=88),
            ]
            feed.write_text(json.dumps({"videos": incoming}, ensure_ascii=False), encoding="utf-8")
            with patch.object(update, "HTML_PATH", str(page)), \
                    patch.object(sys, "argv", ["update_youtube.py", "--file", str(feed), "--no-translate"]):
                update.main()
                first = page.read_text(encoding="utf-8")
                videos = update.read_block(first, "YOUTUBE_DATA")[0]
                by_id = {v["videoId"]: v for v in videos["videos"]}
                self.assertEqual(by_id["curated0001"]["intro"], "整理后的导语")
                self.assertEqual(by_id["curated0001"]["summary"]["sections"], [{"label": "过程", "text": "整理后的分点"}])
                self.assertEqual(by_id["curated0001"]["discussion"], [{"topic": "主题", "points": [{"s": "整理后的讨论"}]}])
                self.assertEqual(by_id["brandnew0001"]["intro"], "全新导语")
                self.assertEqual(by_id["brandnew0001"]["discussion"][0]["topic"], "价格与尺寸")
                self.assertEqual(by_id["brandnew0001"]["views"], 88)
                for vid in ("legacy00001", "curated0001", "brandnew0001"):
                    for retired in ("feedback", "sampled", "sentiment", "themes", "commentSummary",
                                    "summarySource", "summaryPoints", "aiSummary", "briefAuto", "briefPoints"):
                        self.assertNotIn(retired, by_id[vid])
                update.main()
                self.assertEqual(page.read_text(encoding="utf-8"), first)

    def test_retired_fields_are_stripped(self):
        row = dict(feedback=dict(pos=1), sampled=5, sentiment={}, themes=[], commentSummary="偏正面",
                   briefPoints=[dict(s="旧")],
                   summary={"basis": "description", "basisText": "b", "coverage": "c", "sections": [], "timeline": []},
                   topComments=[dict(text="很好", likes=2, sent="pos")])
        update.strip_retired(row)
        self.assertEqual(row["summary"]["basis"], "description")
        self.assertEqual(row["topComments"], [dict(text="很好", likes=2)])
        for k in ("feedback", "sampled", "sentiment", "themes", "commentSummary", "briefPoints"):
            self.assertNotIn(k, row)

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
            history = dict(videoId="old", fetchedAt=today, title="历史", intro="Old description",
                           briefSource="description")
            prefix, suffix = "新闻\n" + update.START_MARK, update.END_MARK + "\n游戏"
            page.write_text(prefix + "const YOUTUBE_DATA = " +
                            json.dumps({"videos": [history]}) + ";" + suffix, encoding="utf-8")
            incoming = dict(videoId="new", title="New arrival", views=10, transcriptText="private",
                            intro="New arrival", briefSource="description")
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
                self.assertEqual(prior["intro"], "旧简介")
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
