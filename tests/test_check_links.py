from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from helpers import load_script

links = load_script("check-links")


class CleanUrlTests(unittest.TestCase):
    def test_trailing_markdown_punctuation_is_trimmed(self):
        self.assertEqual(links.clean_url("https://example.com/a)."), "https://example.com/a")
        self.assertEqual(links.clean_url("https://example.com/a**"), "https://example.com/a")
        self.assertEqual(links.clean_url("https://example.com/a;,"), "https://example.com/a")
        self.assertEqual(links.clean_url("https://example.com/a]"), "https://example.com/a")

    def test_balanced_parentheses_and_underscores_are_kept(self):
        self.assertEqual(links.clean_url("https://en.wikipedia.org/wiki/Foo_(bar)"), "https://en.wikipedia.org/wiki/Foo_(bar)")
        self.assertEqual(links.clean_url("https://example.com/a_b_"), "https://example.com/a_b_")

    def test_inline_code_urls_are_skipped_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text(
                "[api](https://real-host.dev/x) `https://api.real-host.dev/v7`\n"
                "```bash\ncurl https://code.real-host.dev/ignored\n```\n"
                "a plain https://plain.real-host.dev/path link\n",
                encoding="utf-8",
            )
            urls = links.iter_urls(root)
            self.assertIn("https://real-host.dev/x", urls)
            self.assertIn("https://plain.real-host.dev/path", urls)
            self.assertNotIn("https://api.real-host.dev/v7", urls)
            self.assertNotIn("https://code.real-host.dev/ignored", urls)
            with_code = links.iter_urls(root, include_inline_code=True)
            self.assertIn("https://api.real-host.dev/v7", with_code)

    def test_placeholder_and_reserved_hosts_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text(
                "[1](http://localhost:8080/x) [2](https://yourdomain.com/api) [3](https://foo.example.org/x) [4](https://real-host.dev/x)\n",
                encoding="utf-8",
            )
            urls = links.iter_urls(root)
            self.assertEqual(list(urls), ["https://real-host.dev/x"])


class ClassifyTests(unittest.TestCase):
    def test_classification_buckets(self):
        self.assertEqual(links.classify(200, ""), "ok")
        self.assertEqual(links.classify(301, ""), "ok")
        self.assertEqual(links.classify(403, ""), "blocked")
        self.assertEqual(links.classify(429, ""), "blocked")
        self.assertEqual(links.classify(404, ""), "broken")
        self.assertEqual(links.classify(410, ""), "broken")
        self.assertEqual(links.classify(500, ""), "unverifiable")
        self.assertEqual(links.classify(0, "timeout"), "unverifiable")


if __name__ == "__main__":
    unittest.main()
