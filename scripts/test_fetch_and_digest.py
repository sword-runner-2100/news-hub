"""离线模拟新闻链接解析与企业微信早报排版，不执行真实抓取或推送。"""
import unittest
from unittest.mock import patch

import fetch_news as news
import push_wechat as wechat


def redirect(key):
    return "https://www.bing.com/news/apiclick.aspx?id=" + key


class SelectionTests(unittest.TestCase):
    @patch.object(news, "log")
    @patch.object(news, "resolve_real_url", side_effect=lambda url: url)
    def test_only_selected_links_are_resolved(self, resolve, _):
        rows = [{"topic": topic, "url": redirect(topic + str(i))}
                for topic in ("ubisoft", "temu") for i in range(200)]
        result = news.select_news(rows, 8)
        self.assertEqual(result, rows[:8] + rows[200:208])
        self.assertEqual(resolve.call_count, 16)
        self.assertCountEqual([call.args[0] for call in resolve.call_args_list],
                              [row["url"] for row in result])
        self.assertTrue(all(not row["直链"] for row in result))

    @patch.object(news, "log")
    @patch("urllib.request.urlopen")
    def test_direct_link_success_and_shared_address(self, urlopen, _):
        target = "https://media.example/article"
        urlopen.return_value.__enter__.return_value.geturl.return_value = target
        rows = [{"topic": topic, "url": redirect("shared")} for topic in ("ubisoft", "temu")]
        rows.append({"topic": "temu", "url": "https://media.example/?ref=bing.com/news/apiclick"})
        result = news.select_news(rows, 3)
        self.assertEqual([row["url"] for row in result[:2]], [target, target])
        self.assertTrue(all(row["直链"] for row in result[:2]))
        self.assertEqual(result[-1]["url"], "https://media.example/?ref=bing.com/news/apiclick")
        urlopen.assert_called_once()

    @patch("urllib.request.urlopen")
    def test_bad_redirects_keep_the_original(self, urlopen):
        for target in (redirect("other"), "https://www.bing.com/", "ftp://example.org/", "http://"):
            urlopen.return_value.__enter__.return_value.geturl.return_value = target
            self.assertEqual(news.resolve_real_url(redirect("1")), redirect("1"))
        urlopen.side_effect = TimeoutError()
        self.assertEqual(news.resolve_real_url(redirect("1")), redirect("1"))


class DigestTests(unittest.TestCase):
    def compose(self, rows, steam=None):
        content = wechat.build_content({"date": "2026-12-29", "items": rows}, steam)
        self.assertLessEqual(len(content.encode("utf-8")), wechat.MAX_BYTES)
        self.assertIn("新闻早报 · 12-29", content)
        self.assertIn("今日新增 %d 条" % len(rows), content)
        return content

    def test_multibyte_budget_keeps_complete_news_and_both_topics(self):
        rows = [{"topic": "ubisoft" if i < 10 else "temu", "title": "标题%02d" % i,
                 "summary": "摘要%02d" % i + "🌅" * 60, "url": "https://example.org/%02d" % i,
                 "source": "来源%02d" % i, "cat": "产品"} for i in range(20)]
        content = self.compose(rows)
        seen = 0
        for item in rows:
            if item["title"] in content:
                self.assertIn(wechat.news_block(item), content)
                seen += 1
            else:
                self.assertNotIn(item["summary"], content)
                self.assertNotIn(item["source"], content)
        self.assertGreater(seen, 0)
        self.assertLess(seen, len(rows))
        self.assertIn("**育碧**", content)
        self.assertIn("**Temu**", content)
        self.assertIn("另有 %d 条未列出" % (len(rows) - seen), content)

    def test_too_long_without_metadata_does_not_block_later_items(self):
        long_row = {"topic": "temu", "title": "过长", "url": "https://example.org/" + "a" * 4000}
        content = self.compose([long_row, {"topic": "temu", "title": "简讯"}])
        self.assertNotIn("过长", content)
        self.assertIn("**简讯**", content)
        self.assertIn("另有 1 条未列出", content)
        content = self.compose([long_row])
        self.assertNotIn("**Temu**", content)
        self.assertIn("另有 1 条未列出", content)

    def test_absent_steam_and_optional_footer(self):
        rows = [{"topic": "ubisoft", "title": "简讯"}]
        for steam in (None, {}, {"games": None}, {"games": [None, {}, {"nameCn": "游戏", "current": None}]}):
            self.assertNotIn("Steam", self.compose(rows, steam))
        content = self.compose(rows, {"games": [None, {"nameCn": "游戏一", "current": 0},
                                                {"nameCn": "游戏二", "current": 12345}]})
        self.assertIn("游戏一 0 / 游戏二 12,345", content)
        self.assertNotIn("未列出", content)
        content = self.compose(rows, {"games": [{"nameCn": "长" * 2000, "current": 1}]})
        self.assertIn("**简讯**", content)
        self.assertNotIn("Steam", content)
