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
    def test_translation_then_feedback(self, offline, read_covers):
        v = dict(title="Review", titleOriginal="Review", channel="Workshop",
                 topComments=[{"text": "The saw broke"}, {"text": "Great video"}])
        offline.return_value = {"Review": "测评", "Workshop": "工坊", "The saw broke": "工具坏了",
                                "Great video": "视频很精彩", "sawmill": "锯木机"}
        read_covers.return_value = [(v, [[12, 14, 60, 30, "sawmill"]])]
        cards.localize([v])
        self.assertEqual(v["titleOriginal"], "Review")
        self.assertEqual(v["channelZh"], "工坊")
        self.assertEqual(v["coverZh"], [[12, 14, 60, 30, "锯木机"]])
        self.assertEqual(v["feedback"]["neg"], 1)
        self.assertEqual(v["feedback"]["pos"], 0)

    def test_curated_review_and_overlay_survive_automatic_fetch(self):
        old = dict(title="实测", titleOriginal="Test", channelZh="中文频道", intro="实际体验",
                   feedback=dict(reviewed=True, total=5, pos=1, neg=1, take="褒贬不一"),
                   coverZh=[[10, 0, 60, 18, "好用吗"]], topComments=[dict(text="做工很好")],
                   chapters=[dict(ts="1:20", name="实测")], summarySource="ai", aiSummary="字幕内容")
        incoming = dict(title="Test", titleOriginal="Test", summary="English",
                        topComments=[dict(text="Foreign")], views=234)
        carry_summary(old, incoming)
        for key in old:
            self.assertEqual(old[key], incoming[key])
        self.assertEqual(incoming["views"], 234)
        cards.localize([incoming])
        self.assertEqual(old["feedback"], incoming["feedback"])
