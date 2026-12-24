"""商品反馈只统计能从热评本身确认的判断。"""
import unittest

from product_feedback import build_feedback


def summarize(*texts):
    return build_feedback([{"text": text, "likes": i * 500} for i, text in enumerate(texts)])


class ProductFeedbackTests(unittest.TestCase):
    def test_empty_or_invalid(self):
        for rows in (None, [], [None, {}, {"text": None}, {"text": "   "}]):
            with self.subTest(rows=rows):
                out = build_feedback(rows)
                self.assertEqual(set(out), {"pos", "neg", "total", "take"})
                self.assertEqual((out["pos"], out["neg"], out["total"]), (0, 0, 0))
                self.assertIn("暂无", out["take"])

    def test_scopes_and_weighting(self):
        out = summarize("商品质量很好，做工不错，质量真的好！", "用两天就坏了",
                        "你太美了", "发货很慢", "我也有一双，尺码正好。")
        self.assertEqual((out["pos"], out["neg"], out["total"]), (2, 2, 5))
        self.assertIn("认可商品质量", out["take"])
        self.assertIn("商品损坏", out["take"])

    def test_creator_praise_ads_questions_and_untranslated(self):
        rows = ["我好喜欢你的视频，天天追！", "视频的质量很棒，完美！", "主持人穿什么都漂亮",
                "你和哥哥真的好可爱", "这东西太好笑了", "剪辑质量差", "你拍的东西真好看",
                "我想买，这款耳机好用吗", "商品质量不错？", "求链接，听说质量不错",
                "这东西真好用，输入我的优惠码领赠品", "推广评论：产品质量很好，搜索框输入代码",
                "如果质量不错我就买", "没觉得这件商品质量好", "质量差不多", "好不好用",
                "手机没坏", "我喜欢你的视频，质量很好", "从没遇到货不对板", "Not worth it", "❤"]
        for text in rows:
            with self.subTest(text=text):
                out = summarize(text)
                self.assertEqual((out["pos"], out["neg"], out["total"]), (0, 0, 1))
                self.assertIn("看不出", out["take"])

    def test_does_not_score_mixed_comments(self):
        out = summarize("做工很好，物流太慢了", "鞋子很漂亮，但尺码偏小", "价格便宜，质量差")
        self.assertEqual((out["pos"], out["neg"], out["total"]), (0, 0, 3))

    def test_positive_product_specific_phrases(self):
        for text in ("这些东西真的很实用", "我买的耳机很好用！", "价格实惠", "尺码很合适",
                     "配送速度很快", "我买的东西真的很漂亮", "我对 Temu 挺满意",
                     "收到的都和订单一致", "这款工具性价比非常高"):
            with self.subTest(text=text):
                out = summarize(text)
                self.assertEqual((out["pos"], out["neg"]), (1, 0))
                self.assertNotRegex(out["take"], "[a-zA-Z]")

    def test_failures_and_negation(self):
        for text in ("我收到的商品质量不好", "刚买就坏了", "用了不到两周就开裂",
                     "鞋子不合脚，尺码偏小", "产品不好用", "货不对板", "质量不怎么样",
                     "这款性价比不高", "我在 TEMU 踩过几次坑", "Temu 送货太慢了", "价格太贵"):
            with self.subTest(text=text):
                out = summarize(text)
                self.assertEqual((out["pos"], out["neg"]), (0, 1))
                self.assertNotRegex(out["take"], "[a-zA-Z]")


if __name__ == "__main__":
    unittest.main()
