"""离线验证 Actions 的字幕限时与降级。本测试不调用任何真实网络接口。"""
import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

import fetch_youtube as yt


class CaptionBudgetTests(unittest.TestCase):
    video = {
        "videoId": "-abcdefghij",
        "snippet": {"title": "Temu", "description": "保留这段视频简介。"},
        "statistics": {"viewCount": "48"},
        "contentDetails": {"duration": "PT3M"},
    }
    rows = [(1.1, "This is the first real caption with enough words for the summary.")]

    def setUp(self):
        log = patch.object(yt, "log")
        log.start()
        self.addCleanup(log.stop)

    def test_local_uses_original_chain(self):
        with patch.object(yt, "_fetch_transcript_segs", return_value=self.rows) as capture, \
                patch.object(yt.subprocess, "Popen") as worker, \
                patch.object(yt, "fetch_comments", return_value=[]):
            video = yt.summarize_video(self.video, "dummy")
            capture.assert_called_once_with(self.video["videoId"])
            worker.assert_not_called()
            self.assertEqual("transcript", video["briefSource"])
            self.assertEqual("This is the first real caption with enough words for the summary.", video["intro"])
            self.assertEqual("transcript", video["summary"]["basis"])
            self.assertEqual("0:01", video["summary"]["timeline"][0]["t"])
            self.assertTrue(video["summary"]["sections"])

    def test_expired_window_preserves_metadata_and_comments(self):
        with patch.object(yt.subprocess, "Popen") as worker, \
                patch.object(yt, "fetch_comments", return_value=[{"text": "测试评论内容足够长", "likes": 1}]):
            video = yt.summarize_video(self.video, "dummy", caption_deadline=0)
            worker.assert_not_called()
            self.assertEqual("description", video["briefSource"])
            self.assertEqual(self.video["snippet"]["description"], video["intro"])
            self.assertEqual(48, video["views"])
            self.assertEqual([{"text": "测试评论内容足够长", "likes": 1}], video["comments"])
            self.assertEqual("description", video["summary"]["basis"])
            self.assertIn(video["tendency"]["label"], ("正向", "负向", "中性", "分歧", "证据不足"))

    def test_new_video_gets_brief_and_discussion_from_valid_comments(self):
        video = {
            "videoId": "abcdefghijk",
            "snippet": {"title": "Temu desk lamp review",
                        "description": "A compact review of a 20 dollar desk lamp with a USB port."},
            "statistics": {"viewCount": "1234"},
            "contentDetails": {"duration": "PT4M2S"},
        }
        comments = [
            {"text": "Download Temu and use my code for 100 dollars coupon", "likes": 99},
            {"text": "I paid 20 dollars and it broke in two days, avoid this seller!", "likes": 50},
            {"text": "The brightness is fine but the USB port is too slow to charge a phone.", "likes": 30},
            {"text": "Thanks!", "likes": 8},
        ]
        with patch.object(yt, "fetch_comments", return_value=comments):
            row = yt.summarize_video(video, "dummy", caption_deadline=0)
        self.assertEqual(row["briefSource"], "description")
        self.assertTrue(row["intro"].startswith("A compact review"))
        self.assertTrue(row["discussion"])
        self.assertTrue(all(d["topic"] and d["points"] for d in row["discussion"]))
        points = [x["s"] for d in row["discussion"] for x in d["points"]]
        self.assertEqual(len(points), 2)
        self.assertTrue(all(8 <= len(x) <= 100 for x in points))
        self.assertIn("20 dollars", points[0])
        self.assertEqual([c["likes"] for c in row["comments"]], [50, 30])
        self.assertTrue(row["tendency"]["label"] in ("正向", "负向", "中性", "分歧", "证据不足"))
        self.assertIn("纳入分析的观众样本 2 条评论、2 位去重观众", row["tendency"]["scope"])
        self.assertEqual(row["commentStats"]["displayed"], 2)
        self.assertEqual(row["commentStats"]["analyzedComments"], 2)
        self.assertEqual(row["commentStats"]["replies"], 0)
        for retired in ("feedback", "sampled", "sentiment", "themes", "commentSummary"):
            self.assertNotIn(retired, row)
        self.assertTrue(row["briefAuto"])

    def test_timeout_stops_only_caption_worker(self):
        with patch.object(yt.subprocess, "Popen") as popen, \
                patch.object(yt.time, "monotonic", return_value=100), \
                patch.object(yt.os, "killpg", create=True) as killpg:
            proc = popen.return_value.__enter__.return_value
            proc.communicate.side_effect = subprocess.TimeoutExpired("worker", 1)
            self.assertEqual([], yt._caption_segments(self.video["videoId"], 101))
            proc.communicate.assert_called_once_with(timeout=1)
            self.assertTrue(popen.call_args.kwargs["start_new_session"])
            if os.name == "posix":
                killpg.assert_called_once_with(proc.pid, yt.signal.SIGKILL)
            else:
                proc.kill.assert_called_once()
            proc.wait.assert_called_once()

    def test_success_and_invalid_output(self):
        with patch.object(yt.subprocess, "Popen") as popen, \
                patch.dict(os.environ, {"YOUTUBE_API_KEY": "dummy"}), \
                patch.object(yt.time, "monotonic", return_value=10):
            proc = popen.return_value.__enter__.return_value
            proc.returncode = 0
            proc.communicate.return_value = (json.dumps(self.rows).encode(), None)
            self.assertEqual([list(self.rows[0])], yt._caption_segments(self.video["videoId"], 90))
            proc.communicate.assert_called_once_with(timeout=yt.CI_CAPTION_SECONDS)
            self.assertNotIn("YOUTUBE_API_KEY", popen.call_args.kwargs["env"])
            for invalid in (b"broken", b"[null]", b'[[0,42]]'):
                proc.communicate.return_value = (invalid, None)
                self.assertEqual([], yt._caption_segments(self.video["videoId"], 90))

    def test_worker_prints_json_without_loading_api_key(self):
        def capture(video_id):
            print("字幕工具的诊断信息")
            self.assertEqual(self.video["videoId"], video_id)
            return self.rows

        out = io.StringIO()
        with patch.object(sys, "argv", ["fetch_youtube.py", "--caption-worker=-abcdefghij"]), \
                patch.object(yt, "_fetch_transcript_segs", side_effect=capture), \
                patch.object(yt, "load_api_key") as load, \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            yt.main()
            load.assert_not_called()
        self.assertEqual([list(self.rows[0])], json.loads(out.getvalue()))

    def test_shorter_api_timeout_only_on_actions(self):
        with patch.object(yt.urllib.request, "urlopen") as request:
            request.return_value.__enter__.return_value.read.return_value = b'{"items":[]}'
            for ci, expected in [("true", 10), ("false", 25)]:
                with patch.dict(os.environ, {"GITHUB_ACTIONS": ci}):
                    yt.api_get("videos", {}, "dummy")
                    self.assertEqual(expected, request.call_args.kwargs["timeout"])


if __name__ == "__main__":
    unittest.main()
