"""低价值新闻过滤规则测试：中英文、官方来源与易误伤样本。"""
import unittest

import news_quality as q


class QualityRuleTests(unittest.TestCase):
    def assertReason(self, item, reason):
        self.assertEqual(q.quality_reason(item), reason)

    def test_empty_summary_patch_notes_and_too_short_titles(self):
        self.assertReason({"topic": "ubisoft", "title": "版本 27.0.02 - 补丁说明文章",
                           "summary": "", "source": "Ubisoft"}, "patch-notes")
        self.assertReason({"topic": "ubisoft", "title": "Version 27.0.02 - Patch Notes Article",
                           "summary": "", "source": "Ubisoft"}, "patch-notes")
        self.assertReason({"topic": "ubisoft",
                           "title": "AC Black Flag Resynced Update 1.0.9 Out Today - Full Patch Notes",
                           "summary": "完整更新说明。", "source": "Bing News"}, "patch-notes")
        # 官方来源不做话题关键词校验，但无摘要的短标题 / 赛事 / 预告片仍应过滤
        self.assertReason({"topic": "ubisoft", "title": "猎鹰队", "summary": "",
                           "source": "Ubisoft"}, "short-no-summary")
        self.assertReason({"topic": "ubisoft", "title": "Falcons", "summary": "",
                           "source": "Ubisoft"}, "short-no-summary")

    def test_off_topic_and_generic_finance_or_sports(self):
        self.assertReason({"topic": "temu",
                           "title": "Voya Investment 的 Reinhard：标普 500 指数 2027 年可能达到 8,000 点",
                           "summary": "", "source": "CNBC"}, "off-topic")
        self.assertReason({"topic": "temu",
                           "title": "Voya Investment's Reinhard: S&P 500 could hit 8,000 in 2027",
                           "summary": "", "source": "CNBC"}, "off-topic")
        self.assertReason({"topic": "temu",
                           "title": "萨克拉门托国王队为发放带有“海绵宝宝”拼写错误的冷藏袋而道歉",
                           "summary": "", "source": "Yahoo Sports"}, "off-topic")
        self.assertReason({"topic": "temu", "title": "Anthropic 等人工智能实验室正在追逐 100 万亿美元的奖金",
                           "summary": "", "source": "CNBC"}, "off-topic")

    def test_esports_and_trailers_only_when_summary_missing(self):
        self.assertReason({"topic": "ubisoft", "title": "R6 电竞 | BLAST R6 第 2 阶段将于今年 9 月拉开帷幕",
                           "summary": "", "source": "Ubisoft"}, "esports-no-summary")
        self.assertReason({"topic": "ubisoft",
                           "title": "无论您身在何处，都可以在 VRChat 上获得 R6 Osaka Major 的前排座位",
                           "summary": "", "source": "Ubisoft"}, "esports-no-summary")
        # 带摘要的电竞商业新闻是有效信息，不应误杀
        self.assertIsNone(q.quality_reason({
            "topic": "ubisoft", "source": "Bing News",
            "title": "R6 Esports 2027：Ubisoft 将六场邀请赛奖金池削减至 200 万美元",
            "summary": "育碧公布了 2027 年彩虹六号电竞计划与奖金调整。"}))
        self.assertReason({"topic": "ubisoft", "title": "骑士共和国 - 暑假第 3 季预告片",
                           "summary": "", "source": "Ubisoft"}, "trailer-no-summary")

    def test_promo_and_quote_pages_but_keep_regulatory_news(self):
        self.assertReason({"topic": "ubisoft",
                           "title": "Ubisoft Switch eShop 促销现已上线，最高 90% 折扣",
                           "summary": "多款育碧游戏参与折扣。", "source": "Bing News"}, "promo")
        self.assertReason({"topic": "ubisoft", "title": "本周《飙酷车神》 - 12 月 29 日",
                           "summary": "", "source": "Ubisoft"}, "promo")
        self.assertReason({"topic": "ubisoft", "title": "Ubisoft Entertainment SA (UBI.PA) 股价、新闻、行情和历史",
                           "summary": "", "source": "Yahoo! Finance"}, "stock-quote")
        self.assertIsNone(q.quality_reason({
            "topic": "temu", "source": "Bing News", "title": "Temu 更改折扣和评论的重要规则",
            "summary": "欧盟压力下 Temu 调整折扣展示与评论规则。"}))
        self.assertIsNone(q.quality_reason({
            "topic": "temu", "source": "Bing News",
            "title": "在欧盟调查后，Temu同意停止施压销售，并使折扣更加透明",
            "summary": "Temu 与欧盟消费者保护机构达成承诺。"}))

    def test_keep_legit_no_summary_and_official_posts(self):
        self.assertIsNone(q.quality_reason({
            "topic": "ubisoft", "source": "Polygon.com",
            "title": "Ubisoft刚刚为玩家送上了最好的圣诞礼物：无需联网", "summary": ""}))
        self.assertIsNone(q.quality_reason({
            "topic": "ubisoft", "source": "Ubisoft",
            "title": "《雷曼传奇：重制版》和Snowdrop：科技与创意的碰撞", "summary": ""}))
        self.assertIsNone(q.quality_reason({
            "topic": "temu", "source": "LinkedIn", "cat": "官方",
            "title": "Temu 加大主动排查商品问题的力度", "summary": ""}))
        self.assertIsNone(q.quality_reason({
            "topic": "temu", "source": "LinkedIn", "cat": "官方",
            "title": "SD Calabria 是一家意大利家族经营的手工腌制肉类和奶酪制造商",
            "summary": "这家意大利家族企业入驻 Temu 后拓展了海外市场。"}))
        # 有摘要的正常财经/监管新闻不受影响
        self.assertIsNone(q.quality_reason({
            "topic": "temu", "source": "CNBC",
            "title": "Temu 母公司的季度营收超出预期",
            "summary": "拼多多控股公布最新季度业绩，Temu 继续扩张。"}))

    def test_valid_summary_rejects_empty_short_and_placeholder(self):
        self.assertFalse(q.has_valid_summary({"summary": ""}))
        self.assertFalse(q.has_valid_summary({"summary": "   "}))
        self.assertFalse(q.has_valid_summary({"summary": "点击查看"}))
        self.assertFalse(q.has_valid_summary({"summary": "Read more"}))
        self.assertFalse(q.has_valid_summary({"summary": "太短"}))
        self.assertTrue(q.has_valid_summary({"summary": "<p>这是一段有效的新闻摘要内容。</p>"}))

    def test_topic_relevance(self):
        self.assertTrue(q.is_topic_relevant({"topic": "temu", "title": "Temu 在欧洲调整卖家政策"}))
        self.assertTrue(q.is_topic_relevant({"topic": "temu", "title": "拼多多旗下平台扩大本地仓"}))
        self.assertTrue(q.is_topic_relevant({"topic": "ubisoft", "title": "《刺客信条》新作公布"}))
        self.assertFalse(q.is_topic_relevant({"topic": "ubisoft", "title": "GTA 6 销量创新高"}))
        self.assertFalse(q.is_topic_relevant({"topic": "temu", "title": "标普 500 指数再创新高"}))


if __name__ == "__main__":
    unittest.main()
