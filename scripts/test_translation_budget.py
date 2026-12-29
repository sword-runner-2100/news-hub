"""新闻批量翻译的总时限、降级和品牌词保护。所有请求均为模拟。"""
import time
import unittest
from threading import Event
from unittest.mock import patch

import fetch_news as news


class TranslationBudgetTests(unittest.TestCase):
    def setUp(self):
        for name in ("log", "_gtx", "_mymemory"):
            mock = patch.object(news, name)
            setattr(self, name, mock.start())
            self.addCleanup(mock.stop)

    def test_zero_budget_keeps_input_without_requests(self):
        items = [{"title": "Some news", "summary": "Details"}]
        self.assertIs(news.translate(items, budget=0), items)
        self.assertEqual(items, [{"title": "Some news", "summary": "Details"}])
        self._gtx.assert_not_called()
        self._mymemory.assert_not_called()

    def test_fallback_uses_only_remaining_time(self):
        self._gtx.return_value = ""
        self._mymemory.return_value = "新闻标题"
        with patch.object(news.time, "monotonic", side_effect=[0, 8, 8, 9]):
            self.assertEqual(news.translate_one("News", {}, deadline=9.5), ("新闻标题", True))
        self._gtx.assert_called_once_with("News", timeout=8)
        self._mymemory.assert_called_once_with("News", timeout=1.5)

    def test_expired_result_not_cached_or_retried(self):
        self._gtx.return_value = "迟到的译文"
        cache = {}
        with patch.object(news.time, "monotonic", side_effect=[0, 2]):
            self.assertEqual(news.translate_one("News", cache, deadline=1), ("News", False))
        self.assertEqual(cache, {})
        self._mymemory.assert_not_called()

    def test_deduplicates_text_and_keeps_original_brand(self):
        self._gtx.return_value = "品牌名丢失"
        self._mymemory.return_value = "QX0QX 发布 QX1QX"
        items = [{"title": "Ubisoft presents Trailer", "summary": "这是中文摘要"},
                 {"title": "这是中文标题", "summary": "Ubisoft presents Trailer"}]
        news.translate(items)
        self.assertEqual(items, [{"title": "Ubisoft 发布预告片", "summary": "这是中文摘要"},
                                 {"title": "这是中文标题", "summary": "Ubisoft 发布预告片"}])
        self._gtx.assert_called_once()
        self._mymemory.assert_called_once()

    def test_slow_request_does_not_block_partial_results_or_write_back_late(self):
        release, stopped = Event(), Event()

        def stalled(text, timeout):
            if text == "Slow":
                release.wait(3)
                stopped.set()
                return "迟到的译文"
            return "及时的译文"

        self._gtx.side_effect = stalled
        items = [{"title": "Fast", "summary": "Slow"}]
        try:
            start = time.monotonic()
            news.translate(items, budget=0.2)
            self.assertLess(time.monotonic() - start, 1.5)
            self.assertEqual(items, [{"title": "及时的译文", "summary": "Slow"}])
        finally:
            release.set()
        self.assertTrue(stopped.wait(1))
        self.assertEqual(items, [{"title": "及时的译文", "summary": "Slow"}])
        self._mymemory.assert_not_called()
