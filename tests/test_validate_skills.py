from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, load_script

validate = load_script("validate-skills")


def make_report():
    return validate.Report()


def make_skill(body, name="gdal", category="gis", description=None):
    description = description or "Use when processing raster data with GDAL CLI and troubleshooting format errors."
    return (
        "---\n"
        "name: " + name + "\n"
        "description: \"" + description + "\"\n"
        "license: MIT\n"
        "metadata:\n"
        "  category: " + category + "\n"
        "  tags: \"gdal, raster, vector, cli, conversion, reprojection\"\n"
        "---\n" + body
    )


GOOD_BODY = (
    "\n# GDAL\n\n"
    "**最新版本：** 3.13.3（截至 2026-11，[来源](https://example.com)）\n\n"
    "## 概述\n\n说明\n\n"
    "## 环境准备\n\n```bash\napt install gdal-bin\n```\n\n"
    "## 典型工作流\n\n```bash\nogrinfo --version\n```\n\n"
    "## 常见问题\n\n| 问题 | 原因 | 处置 |\n|------|------|------|\n"
    "| a | b | c |\n| d | e | f |\n| g | h | i |\n| j | k | l |\n| m | n | o |\n\n"
    "## AI 使用建议\n\n- 先探测版本\n\n"
    "## 相关技能\n\n- [shapely](../shapely/SKILL.md)\n\n"
    "## 参考资源\n\n- 官方文档\n"
)


class FenceTests(unittest.TestCase):
    def test_closed_fence_with_language_passes(self):
        report = make_report()
        validate.validate_body(Path("gis/gdal/SKILL.md"), GOOD_BODY, report, is_skill=True)
        self.assertEqual(report.errors, [])

    def test_unclosed_fence_is_reported(self):
        report = make_report()
        validate.validate_body(Path("gis/gdal/SKILL.md"), GOOD_BODY + "```bash\necho oops\n", report, is_skill=True)
        self.assertTrue(any("unclosed code fence" in e for e in report.errors), report.errors)

    def test_fence_without_language_is_reported(self):
        report = make_report()
        validate.validate_body(Path("gis/gdal/SKILL.md"), "```\ncode\n```\n", report, is_skill=True)
        self.assertTrue(any("without language" in e for e in report.errors), report.errors)

    def test_nested_longer_fence(self):
        body = "````markdown\n```bash\necho hi\n```\n````\n"
        flags = validate.fenced_line_flags(body.splitlines())
        self.assertEqual(flags, [True, True, True, True, True])
        self.assertEqual(validate.unclosed_fence_line(body.splitlines()), 0)

    def test_tilde_fence_is_not_closed_by_backticks(self):
        lines = ["~~~bash", "echo hi", "```", "echo still code", "~~~"]
        self.assertEqual(validate.unclosed_fence_line(lines), 0)
        self.assertEqual(validate.unclosed_fence_line(lines[:-1]), 1)

    def test_code_inside_fence_does_not_create_headings_or_tables(self):
        body = GOOD_BODY + "\n```markdown\n## 假标题\n| not | faq |\n```\n"
        report = make_report()
        validate.validate_body(Path("gis/gdal/SKILL.md"), body, report, is_skill=True)
        self.assertEqual(report.errors, [])


class FrontmatterTests(unittest.TestCase):
    def test_duplicate_keys_are_reported(self):
        report = make_report()
        lines = ["name: gdal", "name: other", "description: \"Use when x\"", "license: MIT"]
        validate.parse_frontmatter(lines, report, Path("gis/gdal/SKILL.md"))
        self.assertTrue(any("duplicate frontmatter field 'name'" in e for e in report.errors), report.errors)

    def test_duplicate_metadata_keys_are_reported(self):
        report = make_report()
        lines = ["name: gdal", "metadata:", "  category: gis", "  category: cad"]
        validate.parse_frontmatter(lines, report, Path("gis/gdal/SKILL.md"))
        self.assertTrue(any("duplicate metadata key 'category'" in e for e in report.errors), report.errors)


class FreshnessTests(unittest.TestCase):
    def test_valid_and_invalid_months(self):
        ok = make_report()
        validate.validate_freshness(Path("gis/gdal/SKILL.md"), "---\nname: x\n---\n**最新版本：** 1.0（截至 2026-12）\n", ok)
        self.assertEqual(ok.errors, [])
        bad = make_report()
        validate.validate_freshness(Path("gis/gdal/SKILL.md"), "---\nname: x\n---\n截至 2026-13\n", bad)
        self.assertTrue(any("invalid freshness month" in e for e in bad.errors), bad.errors)

    def test_missing_freshness_is_reported(self):
        report = make_report()
        validate.validate_freshness(Path("gis/gdal/SKILL.md"), "---\nname: x\n---\n# X\n", report)
        self.assertTrue(any("missing freshness marker" in e for e in report.errors), report.errors)


class LinkAndReferenceTests(unittest.TestCase):
    def test_relative_links_and_windows_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "gis/gdal/reference").mkdir(parents=True)
            (root / "gis/gdal/reference/ok.md").write_text("# ok\n", encoding="utf-8")
            target = root / "gis/gdal/SKILL.md"
            good = make_report()
            validate.validate_links(root, target, "[ok](reference/ok.md)\n", good)
            self.assertEqual(good.errors, [])
            bad = make_report()
            validate.validate_links(root, target, "[bad](reference\\missing.md)\n", bad)
            self.assertTrue(any("Windows-style path" in e for e in bad.errors), bad.errors)
            broken = make_report()
            validate.validate_links(root, target, "[bad](reference/nope.md)\n", broken)
            self.assertTrue(any("broken relative link" in e for e in broken.errors), broken.errors)

    def test_reference_file_checks_links_and_fences(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ref = root / "gis/gdal/reference/bad.md"
            ref.parent.mkdir(parents=True)
            ref.write_text("[x](missing.md)\n```bash\necho hi\n", encoding="utf-8")
            report = make_report()
            validate.validate_reference_file(root, ref, ref.read_text(encoding="utf-8"), report)
            joined = "\n".join(report.errors)
            self.assertIn("broken relative link", joined)
            self.assertIn("unclosed code fence", joined)

    def test_reference_file_code_fence_links_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ref = root / "gis/gdal/reference/ok.md"
            ref.parent.mkdir(parents=True)
            ref.write_text("```markdown\n[x](missing.md)\n```\n", encoding="utf-8")
            report = make_report()
            validate.validate_reference_file(root, ref, ref.read_text(encoding="utf-8"), report)
            self.assertEqual(report.errors, [])


class CliTests(unittest.TestCase):
    def test_only_without_matches_fails(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validate-skills.py"), str(ROOT), "--only", "not-a-category"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("matched no files", result.stderr)

    def test_full_repository_passes(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validate-skills.py"), str(ROOT)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
