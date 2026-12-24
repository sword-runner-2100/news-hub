"""避免翻译服务把报错写入新闻简介。"""
import io
import json
import unittest
from unittest.mock import patch

import fetch_news as news


class NewsTranslationTests(unittest.TestCase):
    @patch("urllib.request.urlopen")
    def test_error_response_is_not_a_summary(self, urlopen):
        urlopen.return_value = io.BytesIO(json.dumps({
            "responseStatus": 403,
            "responseData": {"translatedText": "QUERY LENGTH LIMIT EXCEEDED"}
        }).encode())
        self.assertEqual(news._mymemory("Test"), "")
        self.assertEqual(news._mymemory("Long " * 121), "")
        urlopen.assert_called_once()

    @patch.object(news, "_gtx", return_value="Not translated")
    @patch.object(news, "_mymemory", return_value="QUERY LENGTH LIMIT EXCEEDED")
    def test_failure_keeps_original(self, *_):
        self.assertEqual(news.translate_one("Company news", {}), ("Company news", False))

    @patch.object(news, "_gtx", return_value="今天的新闻")
    def test_success_is_cached(self, *_):
        cache = {}
        self.assertEqual(news.translate_one("Today's news", cache), ("今天的新闻", True))
        self.assertEqual(cache, {"Today's news": "今天的新闻"})
