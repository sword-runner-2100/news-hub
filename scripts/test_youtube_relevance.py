"""YouTube Temu 检索词优化、相关性判定与反恶搞过滤测试。"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import fetch_youtube as fetch_yt
import page_io
import update_youtube as update_yt
import youtube_relevance as yr


def _api_video(title, desc="", *, channel="Test Channel", tags=None, category_id="22", duration="PT5M", views="1000"):
    return {
        "snippet": {
            "title": title,
            "description": desc,
            "channelTitle": channel,
            "tags": tags or [],
            "categoryId": category_id,
        },
        "contentDetails": {"duration": duration},
        "statistics": {"viewCount": str(views)},
    }


class QueryOptimizationTests(unittest.TestCase):
    def test_temu_queries_focus_on_shopping_and_ecommerce_and_exclude_memes(self):
        plan = yr.build_search_queries("Temu")
        self.assertGreaterEqual(len(plan), 2)
        queries = [q for q, _ in plan]
        self.assertTrue(any("haul" in q and "unboxing" in q and "开箱" in q for q in queries))
        self.assertTrue(any("ecommerce" in q and "seller" in q and "跨境" in q for q in queries))
        for q in queries:
            self.assertIn("-meme", q)
            self.assertIn("-parody", q)
            self.assertIn('-"temu version"', q)

    def test_non_temu_queries_are_untouched(self):
        for topic in ("Ubisoft", "Assassin's Creed", "Steam Deck", "Nintendo Switch"):
            self.assertFalse(yr.is_temu_query(topic))
            self.assertEqual(yr.build_search_queries(topic), [(topic, "viewCount"), (topic, "date")])


class RealShoppingAndEcommerceKeepTests(unittest.TestCase):
    def test_keep_real_temu_shopping_en_and_zh(self):
        samples = [
            _api_video("I bought 10 gadgets from Temu and tested them", "Full unboxing and review of cheap tech."),
            _api_video("Temu haul: 20 summer finds under $10", "Trying on clothes and home decor."),
            _api_video("I ordered $100 of tech from Temu", "Let's see if these electronics work."),
            _api_video("Temu shopping review: worth it in 2027?", "Honest review after 3 orders."),
            _api_video("在 Temu 买东西开箱测评，10 件平价好物踩雷还是真香？", "真实下单开箱实测。"),
            _api_video("Temu 购物分享：200 元买了哪些家居小家电", "拼多多海外版购物体验。"),
            _api_video("Probé Comida de Temu", "Probando comida comprada en Temu."),
            _api_video("TESTEI 10 PRODUTOS da TEMU que Você NÃO SABIA que PRECISAVA!"),
            _api_video("【闇】TEMUで「Office入り1万円のノートPC」を買って正体を調べた結果…。【福袋】"),
            _api_video("Temu Christmas Fails That Ruined The Holidays! 🎄😳 Special Edition"),
        ]
        for v in samples:
            res = yr.evaluate_video(v)
            self.assertTrue(res["keep"], f"误杀真实购物视频: {v['snippet']['title']} -> {res}")
            self.assertEqual(res["category"], "shopping")

    def test_keep_real_temu_ecommerce_en_and_zh(self):
        samples = [
            _api_video("Temu vs Shein vs Amazon: Cross-Border E-Commerce Battle", "Deep dive into supply chain."),
            _api_video("How US Tariffs and De Minimis Changes Hit Temu Sellers", "Impact on PDD Holdings revenue."),
            _api_video("The Business Model Behind Temu: How Is It So Cheap?", "Subsidies, logistics, and factories."),
            _api_video("Temu 跨境电商半托管模式深度解析：卖家还能赚钱吗？", "从供应链、海外仓与平台规则拆解。"),
            _api_video("拼多多财报解读：Temu 在欧洲的合规与监管挑战", "欧盟调查与关税政策分析。"),
            _api_video("Addictions, contrefaçons : les dessous du phénomène Temu", "Enquête sur la plateforme Temu."),
            _api_video('"ON PERD DES MILLIARDS" La chute BRUTALE de TEMU', "Analyse économique du modèle Temu."),
        ]
        for v in samples:
            res = yr.evaluate_video(v)
            self.assertTrue(res["keep"], f"误杀真实电商视频: {v['snippet']['title']} -> {res}")
            self.assertEqual(res["category"], "ecommerce")


class DerogatoryParodyAndNoiseRejectTests(unittest.TestCase):
    def test_reject_temu_version_and_dollar_store_metaphors(self):
        samples = [
            _api_video("The Temu version of Shark Tank is hilarious"),
            _api_video("Temu version of Batman caught on camera"),
            _api_video("Dollar store / Temu Avengers assemble"),
            _api_video("Debunking Temu Napoleon Dynamite about NASA", "Science debunking video."),
            _api_video("辟谣“Temu 版 Napoleon Dynamite”的 NASA 说法"),
        ]
        for v in samples:
            res = yr.evaluate_video(v)
            self.assertFalse(res["keep"], f"漏放贬损比喻视频: {v['snippet']['title']}")
            self.assertEqual(res["reason"], "derogatory-meme")

    def test_reject_from_temu_memes_and_celebrity_roasts(self):
        samples = [
            _api_video("When you order Messi from Temu 😂"),
            _api_video("When you buy a bodyguard from Temu"),
            _api_video("Mom can we have Avengers? We have Avengers from Temu"),
            _api_video("Ordered a lawyer from Temu"),
            _api_video("Wish/Temu meme compilation 2027"),
            _api_video("Temu Drake spotted singing at Walmart"),
            _api_video("Temu Messi scores insane goal in Sunday league"),
            _api_video("Temu Batman fighting crime in Ohio"),
            _api_video("Temu Sovereign Citizen Gets Pulled Over On Golf Cart"),
            _api_video("Temu Zack Dih FIlms Is FKN WEIRD..."),
            _api_video("Un hacker y zeydax de temu 🤯 #amongus #humor #memes"),
            _api_video("Bro got his haircut from Temu 💀"),
        ]
        for v in samples:
            res = yr.evaluate_video(v)
            self.assertFalse(res["keep"], f"漏放玩梗视频: {v['snippet']['title']}")
            self.assertIn(res["reason"], ("derogatory-meme", "parody-skit", "not-shopping-or-ecommerce"))

    def test_reject_comedy_skit_homonyms_and_clickbait_hashtags(self):
        self.assertEqual(
            yr.reject_reason(_api_video("¡DESCUBRI a MI MAMÁ LIGANDO con EL REPARTIDOR de TEMU!", category_id="23")),
            "parody-skit",
        )
        self.assertEqual(
            yr.reject_reason(_api_video("Temu Comedy Skit: Worst Roast Ever", tags=["comedy", "skit", "parody"], category_id="23")),
            "parody-skit",
        )
        self.assertEqual(
            yr.reject_reason(_api_video("Ten język wymarł 300 lat temu. Dziś mówi nim dziecko w Polsce")),
            "homonym-polish",
        )
        self.assertEqual(
            yr.reject_reason(_api_video("KAPOLRI SUYUDI TEMU BUKTI BARU?")),
            "homonym-indonesian",
        )
        self.assertEqual(
            yr.reject_reason(_api_video("How men become roommates😂 @Temu Mukora #fyp")),
            "personal-name",
        )
        self.assertEqual(
            yr.reject_reason(_api_video("لقاها امرأة ليلة الدخلة🚨😱 #temu", "AI story video")),
            "not-shopping-or-ecommerce",
        )
        self.assertEqual(
            yr.reject_reason(_api_video("Random Ethiopian Talk Show", "Social discussion", channel="TEMU & GESLAW")),
            "off-topic-channel",
        )
        self.assertEqual(
            yr.reject_reason(_api_video("a site worse than temu", "Browsing Alibaba weird listings")),
            "passing-mention",
        )


class BoundaryAntiFalsePositiveTests(unittest.TestCase):
    def test_ordered_from_temu_real_shopping_is_preserved(self):
        boundary_samples = [
            _api_video("I ordered 15 cheap gadgets from Temu and tested them"),
            _api_video("I ordered $100 of tech from Temu and reviewed every item"),
            _api_video("What I ordered from Temu vs what I got (clothing haul)"),
            _api_video("This $235 couch sectional from Temu arrived on our porch in less than a week. Are we keeping it?"),
            _api_video("I Built a MAXED out Gaming Setup from Temu!"),
            _api_video("I Bought a Sawmill From TEMU"),
            _api_video("I bought the Temu version of AirPods and tested them", "Real audio and build quality test."),
        ]
        for v in boundary_samples:
            res = yr.evaluate_video(v)
            self.assertTrue(res["keep"], f"边界真实购物样本被误杀: {v['snippet']['title']} -> {res}")
            self.assertEqual(res["category"], "shopping")


class NonTemuRegressionAndPipelineTests(unittest.TestCase):
    def test_non_temu_topic_not_affected_by_temu_rules(self):
        parody_like_non_temu = _api_video(
            "Ubisoft Assassin's Creed Parody Skit & Meme Compilation",
            "Funny Ubisoft gaming moments.",
            tags=["parody", "meme"],
            category_id="23",
        )
        res = yr.evaluate_video(parody_like_non_temu, query="Ubisoft")
        self.assertTrue(res["keep"])
        self.assertEqual(res["category"], "non-temu")

        details = {
            "ubi11111111": parody_like_non_temu,
            "other222222": _api_video("Completely unrelated cooking video", "Pasta recipe"),
        }
        kept, dropped = fetch_yt.filter_candidates(details, min_duration=60, query="Ubisoft")
        self.assertEqual([v["videoId"] for v in kept], ["ubi11111111"])
        self.assertEqual(dropped, {"off-topic": 1})

    def test_fetch_search_and_filter_candidates_end_to_end(self):
        calls = []

        def fake_api_get(path, params, key, timeout=25):
            calls.append((path, params["q"], params["order"]))
            return {"items": [{"id": {"videoId": "goodshop001"}}, {"id": {"videoId": "badmeme0001"}}]}

        with patch.object(fetch_yt, "api_get", side_effect=fake_api_get), patch.object(fetch_yt.time, "sleep"):
            ids = fetch_yt.search_video_ids("dummy", 48, query="Temu")
        self.assertEqual(ids, ["goodshop001", "badmeme0001"])
        self.assertEqual(len(calls), len(yr.build_search_queries("Temu")))

        details = {
            "goodshop001": _api_video("I ordered 15 cheap gadgets from Temu and tested them", views="50000"),
            "goodecom001": _api_video("Temu 跨境电商半托管与关税影响分析", views="30000"),
            "badmeme0001": _api_video("When you order Batman from Temu 😂", views="900000"),
            "badver00001": _api_video("The Temu version of Drake", views="400000"),
            "badshort001": _api_video("Temu unboxing", duration="PT20S", views="80000"),
        }
        kept, dropped = fetch_yt.filter_candidates(details, min_duration=60, query="Temu")
        self.assertEqual({v["videoId"] for v in kept}, {"goodshop001", "goodecom001"})
        self.assertEqual(dropped.get("derogatory-meme"), 2)
        self.assertEqual(dropped.get("short-duration"), 1)

    def test_update_youtube_blocks_new_auto_parody_but_keeps_legit(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "index.html"
            feed = Path(tmp) / "feed.json"
            existing = {
                "videoId": "existing001",
                "title": "Temu 开箱实测",
                "titleOriginal": "Temu unboxing review",
                "fetchedAt": "2027-01-01",
                "views": 100,
                "intro": "已有整理视频。",
            }
            page.write_text(
                "<html><script>\n/* <<<YOUTUBE_DATA_START>>> */\nconst YOUTUBE_DATA = "
                + json.dumps({"updatedAt": "2027-01-01T09:00", "videos": [existing]}, ensure_ascii=False)
                + ";\n/* <<<YOUTUBE_DATA_END>>> */\n</script></html>",
                encoding="utf-8",
            )
            payload = {
                "updatedAt": "2027-01-01T21:00",
                "query": "Temu",
                "videos": [
                    {
                        "videoId": "newparody01",
                        "title": "When you order Messi from Temu",
                        "titleOriginal": "When you order Messi from Temu",
                        "intro": "Funny meme video.",
                        "briefAuto": True,
                        "views": 999999,
                    },
                    {
                        "videoId": "newshop0001",
                        "title": "我在 Temu 下单了 15 个数码小玩意并逐一实测",
                        "titleOriginal": "I ordered 15 cheap gadgets from Temu and tested them",
                        "intro": "开箱并逐件测试。",
                        "briefAuto": True,
                        "views": 12345,
                    },
                ],
            }
            feed.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            buf = io.StringIO()
            with patch.object(update_yt, "HTML_PATH", str(page)), \
                    patch.object(sys, "argv", ["update_youtube.py", "--file", str(feed), "--no-backup", "--no-translate"]), \
                    redirect_stdout(buf):
                update_yt.main()
            merged = page_io.read_block(page.read_text(encoding="utf-8"), "YOUTUBE_DATA")[0]["videos"]
            ids = {v["videoId"] for v in merged}
            self.assertIn("existing001", ids)
            self.assertIn("newshop0001", ids)
            self.assertNotIn("newparody01", ids)
            self.assertIn("[FILTER]", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
