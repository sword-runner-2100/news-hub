"""在线翻译失败、来源变更和重复合并的离线测试。"""
import unittest
from unittest.mock import patch

import localize_cards as cards
from update_youtube import carry_summary


class LocalizeCardsTests(unittest.TestCase):
    def test_rejects_changed_prices_foreign_and_garbage(self):
        for text in ("我付了 120 美元", "我付了 12 美元 buying this", "<unk> 12 元", "好吧好吧好吧好吧 12"):
            self.assertFalse(cards.acceptable("I paid 12 dollars", text))
        self.assertTrue(cards.acceptable("I paid 12 dollars", "我付了12美元"))

    def test_caption_terms_need_no_download(self):
        self.assertEqual(cards.offline(["TEMU FAILS", "sawmill"]),
                         {"TEMU FAILS": "购物翻车", "sawmill": "锯木机"})

    @patch.object(cards, "read_covers")
    @patch.object(cards, "offline")
    def test_translation_then_brief_fields(self, offline, read_covers):
        v = dict(title="Review", titleOriginal="Review", channel="Workshop",
                 intro="Review", briefPoints=[dict(s="The saw broke")],
                 summary={"basis": "description", "basisText": "依据", "coverage": "覆盖",
                          "sections": [{"label": "细节", "text": "The saw broke"}], "timeline": []},
                 discussion=[{"topic": "质量", "points": [{"s": "Great video"}]}],
                 tendency={"label": "中性", "reason": "r", "scope": "s"},
                 comments=[{"text": "The saw broke"}, {"text": "Great video"}])
        offline.return_value = {"Review": "测评", "Workshop": "工坊", "The saw broke": "工具坏了",
                                "Great video": "视频很精彩", "sawmill": "锯木机"}
        read_covers.return_value = [(v, [[12, 14, 60, 30, "sawmill"]])]
        cards.localize([v])
        self.assertEqual(v["titleOriginal"], "Review")
        self.assertEqual(v["channelZh"], "工坊")
        self.assertEqual(v["coverZh"], [[12, 14, 60, 30, "锯木机"]])
        self.assertEqual(v["intro"], "测评")
        self.assertEqual(v["summary"]["sections"], [{"label": "细节", "text": "工具坏了"}])
        self.assertEqual(v["discussion"], [{"topic": "质量", "points": [{"s": "视频很精彩"}]}])
        self.assertEqual(v["comments"], [{"text": "工具坏了"}, {"text": "视频很精彩"}])
        self.assertNotIn("feedback", v)

    def test_curated_brief_and_overlay_survive_automatic_fetch(self):
        old = dict(title="实测", titleOriginal="Test", channelZh="中文频道", intro="实际体验",
                   summary={"basis": "transcript", "basisText": "依据：字幕", "coverage": "覆盖",
                            "sections": [{"label": "过程", "text": "分点一"}], "timeline": [{"t": "0:10", "s": "片段"}]},
                   briefSource="transcript",
                   discussion=[{"topic": "主题", "points": [{"s": "评论讨论"}]}],
                   tendency={"label": "分歧", "reason": "理由", "scope": "样本 3 条"},
                   comments=[{"text": "做工很好", "likes": 5}],
                   coverZh=[[10, 0, 60, 18, "好用吗"]], feedback=dict(reviewed=True, take="旧反馈"))
        incoming = dict(title="Test", titleOriginal="Test", intro="English draft",
                        summary={"basis": "description", "basisText": "draft", "coverage": "draft",
                                 "sections": [{"label": "x", "text": "draft"}], "timeline": []},
                        briefSource="description", discussion=[{"topic": "draft", "points": [{"s": "draft"}]}],
                        tendency={"label": "中性", "reason": "draft", "scope": "draft"},
                        comments=[{"text": "Foreign", "likes": 9}], views=234, briefAuto=True)
        carry_summary(old, incoming)
        self.assertEqual(incoming["intro"], "实际体验")
        self.assertEqual(incoming["summary"], old["summary"])
        self.assertEqual(incoming["discussion"], old["discussion"])
        self.assertEqual(incoming["tendency"], old["tendency"])
        self.assertEqual(incoming["comments"], old["comments"])
        self.assertEqual(incoming["views"], 234)
        cards.localize([incoming])
        self.assertEqual(incoming["intro"], "实际体验")
        self.assertNotIn("feedback", incoming)
