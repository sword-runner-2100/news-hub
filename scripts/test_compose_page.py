"""同分钟修订、拒绝降级、避免覆盖输入。"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import compose_page
from test_validate_page import fixture


class ComposeTests(unittest.TestCase):
    def test_preserve_all_three_and_only_data(self):
        before = fixture()
        existing = (before.replace("括号", "同分钟更新").replace('"current":1', '"current":2')
                    .replace('"视频"', '"新视频"').replace("<html>", "<html>旧版界面"))
        result = compose_page.compose(before, existing)
        self.assertEqual(result, existing.replace("旧版界面", ""))

    def test_reject_older_source(self):
        with self.assertRaisesRegex(ValueError, "比模板更旧"):
            compose_page.compose(fixture(), fixture().replace("2026-12-29T09:00","2026-12-28T09:00"))

    def test_never_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            existing = Path(folder) / "index.html"
            existing.write_text(fixture(), encoding="utf-8")
            with patch.object(compose_page, "TEMPLATE", existing), patch("sys.argv", [
                "compose_page", "--data", str(existing), "--output", str(existing)
            ]), self.assertRaises(FileExistsError):
                compose_page.main()
            self.assertEqual(existing.read_text(encoding="utf-8"), fixture())
