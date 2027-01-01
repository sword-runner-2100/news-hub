"""YouTube Temu 检索词优化、相关性判定、反恶搞过滤与存量一致性测试。"""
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
import validate_page
import youtube_relevance as yr

ROOT = Path(__file__).resolve().parents[1]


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
    def test_temu_query_detection_covers_subtopics_and_excludes_non_temu(self):
        for q in ("Temu", "#temu", "Temu gadgets", "Temu sellers", "Temu unboxing", "Temu review", "Temu 跨境电商"):
            self.assertTrue(yr.is_temu_query(q), f"应识别为 Temu 主题: {q}")
        for q in ("Ubisoft", "Assassin's Creed", "Steam Deck", "Nintendo Switch", "systemu", "Temuco"):
            self.assertFalse(yr.is_temu_query(q), f"不应识别为 Temu 主题: {q}")

    def test_build_search_queries_contract_has_no_conflicting_negatives_and_passes_non_temu(self):
        plan = yr.build_search_queries("Temu")
        self.assertEqual(len(plan), 3)
        for q, order in plan:
            self.assertIn(order, ("viewCount", "date"))
            # 每个 OR 分支均显式包含 Temu，不使用括号分组，不带会误伤真实平替测评的冲突负短语
            self.assertNotIn("(", q)
            self.assertNotIn('-"temu version"', q)
            self.assertNotIn('-"dollar store"', q)
            self.assertNotIn("-meme", q)
            for branch in q.split("|"):
                self.assertIn("temu", branch.lower(), f"OR 分支缺少 Temu 约束: {branch}")

        # 子主题查询保持用户意图 + 两路排序
        self.assertEqual(yr.build_search_queries("Temu sellers"), [("Temu sellers", "viewCount"), ("Temu sellers", "date")])

        # 非 Temu 主题原样透传
        for topic in ("Ubisoft", "Assassin's Creed", "Steam Deck", "Nintendo Switch"):
            self.assertEqual(yr.build_search_queries(topic), [(topic, "viewCount"), (topic, "date")])


class RealShoppingAndEcommerceKeepTests(unittest.TestCase):
    def test_keep_real_temu_shopping_en_zh_and_multilingual(self):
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
            # Deepseed 报告关键正例边界
            _api_video("Inside…Exploding Kittens 2-player Version and Streaking Kittens…from TEMU (4K60fps)",
                       "Unboxing the tabletop game ordered from Temu."),
            _api_video("TEMU Ultimate 2025 DESIGNER Dupes 👀🧡 | TEMU WHAT I ORDERED VS WHAT I GOT"),
            _api_video("MY ORDER FROM TEMU TO NIGERIA Vs WHAT I GOT 😂💔 | MY HONEST REVIEW OF THE ITEMS QUALITY"),
            _api_video("This $235 couch sectional from Temu arrived on our porch in less than a week. Are we keeping it?"),
            _api_video("What our $200 Temu couch and $137 Temu 3-in-1 chair look like two months later"),
            _api_video("Temu Tech Got WEIRDER", "盘点 Temu 上造型奇怪的小玩意"),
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
            _api_video("Temu business strategy explained", "An analysis of its pricing and expansion strategy."),
            _api_video("Why Temu Prices Spiked 300x in Pakistan | Real Reason Behind It", "Customs and tariff impact."),
            _api_video("Temu 跨境电商半托管模式深度解析：卖家还能赚钱吗？", "从供应链、海外仓与平台规则拆解。"),
            _api_video("拼多多财报解读：Temu 在欧洲的合规与监管挑战", "欧盟调查与关税政策分析。"),
            _api_video("Addictions, contrefaçons : les dessous du phénomène Temu", "Enquête sur la plateforme Temu."),
            _api_video('"ON PERD DES MILLIARDS" La chute BRUTALE de TEMU', "Analyse économique du modèle Temu."),
        ]
        for v in samples:
            res = yr.evaluate_video(v)
            self.assertTrue(res["keep"], f"误杀真实电商视频: {v['snippet']['title']} -> {res}")
            self.assertEqual(res["category"], "ecommerce")


class ReviewCounterexampleAndBoundaryTests(unittest.TestCase):
    """覆盖 GPT 6.1 Sol 审查报告全部 20 个定向反例及 Deepseed 报告关键反例。"""

    def test_gpt_review_20_directed_counterexamples(self):
        cases = [
            (True, "shopping", "When you order a camera from Temu: full unboxing and review",
             "We actually purchased this camera and test its image quality."),
            (True, "shopping", "Bro bought a camera from Temu: unboxing and image quality test",
             "We paid $30 and test the camera."),
            (True, "shopping", "Temu version of AirPods: unboxing and review",
             "I bought these earbuds from Temu and tested the battery life."),
            (True, "shopping", "Temu版戴森吸尘器开箱实测，便宜能买吗？",
             "我在Temu买了吸尘器，测吸力、噪音和续航。"),
            (True, "ecommerce", "Why do people say Temu version? The impact on Temu sellers and brand reputation",
             "A supply chain and seller analysis, not a sketch."),
            (True, "shopping", "Kupiłem kamerę na Temu rok temu — test po roku",
             "A review of the camera I bought on Temu a year ago."),
            (False, None, "Temu爱因斯坦翻车了，连1+1都不会",
             "这里的Temu是低配的意思，人物搞笑剪辑，没有商品购买。"),
            (False, None, "El Temu de Einstein intenta hacer un test de física 😂",
             "Una imitación barata de Einstein; no hay compras."),
            (False, None, "El profesor de Temu hace un test de física 😂",
             "Es un apodo para burlarse del profesor, no una compra."),
            (False, None, "Temu Einstein fails a science test 😂",
             "A lookalike struggles with a quiz, not a product review."),
            (False, None, "I tested the Temu version of Einstein on a science test",
             "A lookalike takes a science quiz. No purchase or product testing."),
            (False, None, "Our goalkeeper from Temu needs a review 😂",
             "A football match blooper, no shopping."),
            (False, None, "How to cook pasta",
             "Cooking recipe. Download Temu shopping app and use coupon code ABC."),
            (False, None, "Temu Messi vs Amazon goalkeeper parody",
             "A football parody, no commerce."),
            (True, "shopping", "Compré una cámara de Temu y la probé",
             "Prueba real del producto."),
            (True, "ecommerce", "Temu卖家如何配置海外仓与供应链",
             "平台商业模式分析。"),
            (True, "shopping", "Temu Batman costume review",
             "I bought a costume from Temu and reviewed the fabric."),
            (True, "shopping", "Temu Barbie doll unboxing",
             "A real purchased doll from Temu."),
            (True, "ecommerce", "Temu business strategy explained",
             "An analysis of its pricing and expansion strategy."),
            (False, None, "Temu Einstein vs Amazon genius parody",
             "A football parody. No marketplace comparison."),
        ]
        for expected_keep, expected_cat, title, desc in cases:
            res = yr.evaluate_video(_api_video(title, desc))
            self.assertEqual(res["keep"], expected_keep, f"反例判定错误: {title} -> {res}")
            if expected_keep:
                self.assertEqual(res["category"], expected_cat, f"分类错误: {title} -> {res}")

    def test_title_only_memes_without_description_disclaimers_are_still_blocked(self):
        samples = [
            "Temu爱因斯坦翻车了，连1+1都不会",
            "El Temu de Einstein intenta hacer un test de física 😂",
            "El profesor de Temu hace un test de física 😂",
            "Temu Einstein fails a science test 😂",
            "Our goalkeeper from Temu needs a review 😂",
            "Temu Einstein vs Amazon genius parody",
            "Do you know Chiikawa? This is the Temu version 😭💔 #dresstoimpress",
            "Funny meme - Sus keyboard from Temu #memes #fyp",
            "Circus (Temu Version) - Five Nights at Freddy's",
            "When you order Messi from Temu 😂",
            "Mom can we have Avengers? We have Avengers from Temu",
            "Dollar store / Temu Avengers assemble",
            "Wish/Temu meme compilation 2027",
            "Temu Drake spotted singing at Walmart",
            "Temu Sovereign Citizen Gets Pulled Over On Golf Cart",
            "Debunking Temu Napoleon Dynamite about NASA",
            "Un hacker y zeydax de temu 🤯 #amongus #humor #memes",
        ]
        for title in samples:
            res = yr.evaluate_video(_api_video(title))
            self.assertFalse(res["keep"], f"无简介时仍应拦截恶搞/玩梗: {title} -> {res}")

    def test_reject_homonyms_clickbait_and_passing_mentions(self):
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
        self.assertEqual(
            yr.reject_reason(_api_video("How to cook pasta", "Download Temu shopping app and use coupon code ABC.")),
            "affiliate-only",
        )

    def test_ordered_from_temu_real_shopping_boundaries_preserved(self):
        for title in (
            "I ordered 15 cheap gadgets from Temu and tested them",
            "I ordered $100 of tech from Temu and reviewed every item",
            "What I ordered from Temu vs what I got (clothing haul)",
            "I Built a MAXED out Gaming Setup from Temu!",
            "I Bought a Sawmill From TEMU",
            "I bought the Temu version of AirPods and tested them",
        ):
            res = yr.evaluate_video(_api_video(title))
            self.assertTrue(res["keep"], f"真实购物边界句被误杀: {title} -> {res}")


class PipelineHardeningAndStockAuditTests(unittest.TestCase):
    def test_non_temu_topic_not_affected_by_temu_rules(self):
        parody_like_non_temu = _api_video(
            "Ubisoft Assassin's Creed Parody Skit & Meme Compilation",
            "Funny Ubisoft gaming moments.",
            tags=["parody", "meme"],
            category_id="23",
        )
        self.assertEqual(yr.evaluate_video(parody_like_non_temu, query="Ubisoft")["category"], "non-temu")
        details = {
            "ubi11111111": parody_like_non_temu,
            "other222222": _api_video("Completely unrelated cooking video", "Pasta recipe"),
        }
        kept, dropped = fetch_yt.filter_candidates(details, min_duration=60, query="Ubisoft")
        self.assertEqual([v["videoId"] for v in kept], ["ubi11111111"])
        self.assertEqual(dropped, {"off-topic": 1})

    def test_subtopic_temu_query_still_blocks_memes(self):
        meme = _api_video("When you order Messi from Temu 😂")
        for q in ("Temu gadgets", "Temu sellers", "Temu unboxing"):
            self.assertFalse(yr.is_relevant_video(meme, query=q), f"子主题 {q} 应拦截人物梗")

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

    def test_update_youtube_blocks_missing_briefauto_cleans_existing_dedupes_and_recomputes_stats(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "index.html"
            feed = Path(tmp) / "feed.json"
            existing_good = {
                "videoId": "existing001",
                "title": "Temu 开箱实测",
                "titleOriginal": "Temu unboxing review",
                "channel": "ShopCh",
                "fetchedAt": "2027-01-01",
                "views": 100,
                "intro": "已有整理视频。",
            }
            existing_dirty = {
                "videoId": "CNWvedYUGXw",
                "title": "特木主权公民在高尔夫球车上被拦下",
                "titleOriginal": "Temu Sovereign Citizen Gets Pulled Over On Golf Cart",
                "channel": "Frank Sloup",
                "fetchedAt": "2027-01-01",
                "views": 177931,
                "intro": "执法记录解说。",
            }
            page.write_text(
                "<html><script>\n/* <<<YOUTUBE_DATA_START>>> */\nconst YOUTUBE_DATA = "
                + json.dumps({
                    "updatedAt": "2027-01-01T09:00",
                    "stats": {"videos": 99},
                    "videos": [existing_good, existing_dirty],
                }, ensure_ascii=False)
                + ";\n/* <<<YOUTUBE_DATA_END>>> */\n</script></html>",
                encoding="utf-8",
            )
            payload = {
                "updatedAt": "2027-01-01T21:00",
                "videos": [
                    # 1. 缺 briefAuto 的新增人物梗：必须被拦截
                    {
                        "videoId": "nobrief0001",
                        "title": "When you order Messi from Temu",
                        "titleOriginal": "When you order Messi from Temu",
                        "channel": "MemeCh",
                        "intro": "Funny meme video.",
                        "views": 999999,
                    },
                    # 2. 已存脏条目自动重提：必须被清理出页面
                    {
                        "videoId": "CNWvedYUGXw",
                        "title": "特木主权公民在高尔夫球车上被拦下",
                        "titleOriginal": "Temu Sovereign Citizen Gets Pulled Over On Golf Cart",
                        "channel": "Frank Sloup",
                        "intro": "执法记录解说。",
                        "briefAuto": True,
                        "views": 177932,
                    },
                    # 3. 显式人工豁免条目：允许保留
                    {
                        "videoId": "exempt00001",
                        "title": "Temu 特别专题",
                        "titleOriginal": "Temu Special Feature",
                        "channel": "Editorial",
                        "intro": "人工复核豁免保留。",
                        "relevanceReviewed": True,
                        "views": 500,
                    },
                    # 4. 同频道同标题重复视频：自动去重保留高播放量版本
                    {
                        "videoId": "duphigh0001",
                        "title": "Temu 开箱实测",
                        "titleOriginal": "Temu unboxing review",
                        "channel": "ShopCh",
                        "intro": "重发高播放版。",
                        "briefAuto": True,
                        "views": 50000,
                    },
                ],
            }
            feed.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            buf = io.StringIO()
            with patch.object(update_yt, "HTML_PATH", str(page)), \
                    patch.object(sys, "argv", ["update_youtube.py", "--file", str(feed), "--no-backup", "--no-translate"]), \
                    redirect_stdout(buf):
                update_yt.main()
            data = page_io.read_block(page.read_text(encoding="utf-8"), "YOUTUBE_DATA")[0]
            ids = {v["videoId"] for v in data["videos"]}
            self.assertNotIn("nobrief0001", ids)
            self.assertNotIn("CNWvedYUGXw", ids)
            self.assertIn("exempt00001", ids)
            # 同频道同标题只保留更高播放量的一条
            self.assertIn("duphigh0001", ids)
            self.assertNotIn("existing001", ids)
            # stats.videos 与实际数组长度同步一致
            self.assertEqual(data["stats"]["videos"], len(data["videos"]))
            self.assertIn("[FILTER]", buf.getvalue())

    def test_index_html_stock_is_clean_and_stats_consistent(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        data, _ = validate_page.check_page(html)
        yt_data = data["YOUTUBE"]
        videos = yt_data["videos"]
        ids = {v["videoId"] for v in videos}

        self.assertEqual(yt_data["stats"]["videos"], len(videos))
        # 已确认清理的 17 条噪声/玩梗/同形词/来源矛盾/重复项不得残留
        cleaned_ids = {
            "-cwSpItBJHw", "CNWvedYUGXw", "ePNPhPNfXyQ", "yy02wZrLtS0",
            "V63eaHFDeaQ", "dEKqaG4_a4g", "JoK-YVPUAG8", "DRJKaAK0IqI",
            "ZT2dgA1NntQ", "dPvpngOxV6Y", "6aN7dHi5iyk", "xxHPjmpBw0M",
            "9g1bbLsGClw", "hb2TkN6m4wo", "5IBHOJ1sP64", "5pWzeM0IdMQ",
            "xFA8fsQ8KUs",
        }
        self.assertEqual(ids & cleaned_ids, set())
        # 核查保留项：选品浏览 -rP1N95gqjg 与圣诞翻车有效版 -06aVmxjraA 均保留
        self.assertIn("-rP1N95gqjg", ids)
        self.assertIn("-06aVmxjraA", ids)
        # 页面内剩余全部视频均通过相关性校验
        for v in videos:
            res = yr.evaluate_video(v)
            self.assertTrue(res["keep"], f"index.html 存量视频未通过相关性校验: {v['videoId']} -> {res}")


if __name__ == "__main__":
    unittest.main()
