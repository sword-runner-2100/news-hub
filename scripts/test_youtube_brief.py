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

    def test_discussion_and_tendency_from_valid_comments(self):
        rows = brief.build_discussion([
            {"text": "Download Temu and use my code for 100 dollars coupon", "likes": 99},
            {"text": "I paid 20 dollars and it broke in two days, avoid this seller!", "likes": 50},
            {"text": "I paid 20 dollars and it broke in two days, avoid this seller!", "likes": 20},
            {"text": "Actually the tax makes it more expensive than local stores, but the shoes are still cheaper.", "likes": 40},
            {"text": "Thanks!", "likes": 10},
            {"text": "Does the size run small? I usually wear medium and the chart says order one size up.", "likes": 30},
        ])
        self.assertTrue(rows and all(r["topic"] and r["points"] for r in rows))
        texts = [p["s"] for r in rows for p in r["points"]]
        self.assertEqual(len(texts), 3)
        self.assertTrue(all(8 <= len(t) <= 100 for t in texts))
        self.assertIn("20 dollars", texts[0])
        self.assertEqual(brief.build_discussion([{"text": "Thanks!", "likes": 1}]), [])
        self.assertEqual(brief.build_discussion([]), [])

    def test_questions_comparisons_and_history_are_not_positive(self):
        comments = [
            {"text": "请问这个主机一定要联网吗？", "likes": 9},
            {"text": "这里的价格比我那里贵一倍。", "likes": 8},
            {"text": "我们镇以前也叫这个名字，现在才知道由来。", "likes": 7},
            {"text": "我觉得这个语言的历史非常有趣，谢谢分享。", "likes": 6},
        ]
        out = brief.build_tendency(comments, total_comments=30)
        self.assertEqual(out["label"], "中性")
        self.assertIn("纳入分析的观众样本 4 条评论、4 位去重观众", out["scope"])

    def test_explicit_positive_and_negative(self):
        pos = [{"text": f"第{i}次用这个工具很好用，质量扎实，推荐购买。", "likes": i} for i in range(4)]
        neg = [{"text": f"第{i}次买太差了，两天就坏了，完全是垃圾，别买。", "likes": i} for i in range(4)]
        self.assertEqual(brief.build_tendency(pos)["label"], "正向")
        self.assertEqual(brief.build_tendency(neg)["label"], "负向")
        mixed = pos + neg
        self.assertEqual(brief.build_tendency(mixed)["label"], "分歧")
        self.assertEqual(brief.build_tendency([{"text": "谢谢", "likes": 1}])["label"], "证据不足")

    def test_creator_comments_are_excluded_from_analysis(self):
        rows = [
            {"text": "这是创作者本人的说明，不计入观众立场。", "likes": 99, "creator": True, "authorKey": "a-creator"},
            {"text": "这个工具很好用，质量扎实，推荐购买。", "likes": 9, "authorKey": "a-viewer1"},
            {"text": "请问它需要连接网络吗？", "likes": 3, "authorKey": "a-viewer2"},
        ]
        flat = " ".join(x["s"] for t in brief.build_discussion(rows) for x in t["points"])
        self.assertNotIn("创作者本人", flat)
        out = brief.build_tendency(rows, total_comments=40)
        self.assertIn("纳入分析的观众样本 2 条评论、2 位去重观众", out["scope"])
        self.assertIn("创作者本人评论 1 条", out["scope"])

    def test_uncertain_comments_are_not_used_in_analysis(self):
        rows = [
            {"text": "这个工具很好用，质量扎实，推荐购买。", "likes": 9},
            {"text": "10:57 Speed 最先阵亡（原文梗，含义待核）", "likes": 8, "uncertain": True, "orig": "Speed died first"},
            {"text": "语义不明的英文玩梗（见原文）", "likes": 7, "uncertain": True, "orig": "Feels how it how feels it"},
        ]
        d = brief.build_discussion(rows)
        flat = " ".join(x["s"] for t in d for x in t["points"])
        self.assertNotIn("Speed", flat)
        self.assertNotIn("语义不明", flat)
        scope = brief.build_tendency(rows)["scope"]
        self.assertIn("纳入分析的观众样本 1 条评论、1 位去重观众", scope)
        self.assertIn("译文存疑 2 条", scope)
        self.assertEqual(brief.rank_comments(rows)[1].get("orig"), "Speed died first")


if __name__ == "__main__":
    unittest.main()
