"""离线简介清洗与热评过滤规则。"""
import unittest

import youtube_brief as brief


class BriefTests(unittest.TestCase):
    def test_description_cleaning_drops_promo_links_tags_chapters(self):
        desc = """https://temu.com/abc 优惠码 khh7493
#Temu #Haul
00:00 开场
▼社交账号：https://instagram.com/x
我们在 Temu 买了一台 100 美元的咖啡机，开箱后连续测试了三天。
它煮出的浓缩咖啡油脂不错，但装粉量只有 8 克。
[介绍产品的亚马逊链接] 购买链接见主页
"""
        lead, points = brief.brief_from_description(desc)
        text = lead + " " + " ".join(p["s"] for p in points)
        self.assertIn("100 美元的咖啡机", lead)
        self.assertIn("装粉量只有 8 克", text)
        for bad in ("优惠码", "https", "#Temu", "00:00", "亚马逊", "社交账号"):
            self.assertNotIn(bad, text)

    def test_no_valid_description_stays_empty(self):
        for desc in ("", "   ", "商务合作：a@b.com\n#temu #fyp", "http://example.org\n订阅频道"):
            self.assertEqual(brief.brief_from_description(desc), ("", []))

    def test_transcript_points_become_lead_and_bullets(self):
        lead, points = brief.brief_from_transcript([
            {"t": "0:10", "s": "博主在 Temu 买了一台锯木机并开箱。"},
            {"t": "1:20", "s": "钢材看起来扎实，但说明书不清楚，组装要花几天。"},
            {"t": "2:00", "s": "固定原木的夹具存在设计缺陷。"},
        ])
        self.assertEqual(lead, "博主在 Temu 买了一台锯木机并开箱。")
        self.assertEqual([p["s"] for p in points], ["钢材看起来扎实，但说明书不清楚，组装要花几天。", "固定原木的夹具存在设计缺陷。"])

    def test_comments_filter_promo_greeting_and_short(self):
        comments = [
            {"text": "下载 Temu，输入视频里的优惠码可领 100 美元券包", "likes": 99},
            {"text": "感谢分享，圣诞快乐！！！", "likes": 88},
            {"text": "😂😂😂", "likes": 77},
            {"text": "好", "likes": 66},
            {"text": "我用了这个码，结账时却提示要先买满 120 英镑。", "likes": 8},
            {"text": "我用了这个码，结账时却提示要先买满 120 英镑。", "likes": 3},
            {"text": "同款鞋套我穿了三年，到现在还很好用。", "likes": 12},
        ]
        rows = brief.rank_comments(comments)
        self.assertEqual([r["likes"] for r in rows], [12, 8])
        self.assertIn("三年", rows[0]["text"])

    def test_discussion_from_valid_comments_is_short_and_deduped(self):
        rows = brief.build_discussion([
            {"text": "Download Temu and use my code for 100 dollars coupon", "likes": 99},
            {"text": "I paid 20 dollars and it broke in two days, avoid this seller!", "likes": 50},
            {"text": "I paid 20 dollars and it broke in two days, avoid this seller!", "likes": 20},
            {"text": "Actually the tax makes it more expensive than local stores, but the shoes are still cheaper.", "likes": 40},
            {"text": "Thanks!", "likes": 10},
            {"text": "Does the size run small? I usually wear medium and the chart says order one size up.", "likes": 30},
        ])
        texts = [r["s"] for r in rows]
        self.assertEqual(len(texts), 3)
        self.assertTrue(all(8 <= len(t) <= 100 for t in texts))
        self.assertIn("20 dollars", texts[0])
        self.assertEqual(len(set(texts)), 3)
        self.assertEqual(brief.build_discussion([{"text": "Thanks!", "likes": 1}]), [])
        self.assertEqual(brief.build_discussion([]), [])


if __name__ == "__main__":
    unittest.main()
