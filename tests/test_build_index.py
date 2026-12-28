from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, load_script

build = load_script("build-index")

CATEGORIES = ["3d", "ai", "cad", "csharp", "demos", "gis", "iot", "others"]


def write_fixture(root, skill_text=None, category_row=None):
    skill_text = skill_text or (
        "---\nname: gdal\n"
        "description: \"Use when processing raster data with GDAL CLI.\"\n"
        "license: MIT\nmetadata:\n  category: gis\n  tags: \"gdal, raster, vector, cli, conversion\"\n---\n"
        "## 概述\n\n用 `ogr2ogr` 转换矢量；**重投影**与栅格裁剪。\n"
    )
    for category in CATEGORIES:
        rows = ["| 技能 | 简介 |", "|------|------|"]
        if category == "gis":
            rows.append(category_row or "| [gdal](./gdal/SKILL.md) | GDAL 命令行 |")
            (root / "gis/gdal").mkdir(parents=True, exist_ok=True)
            (root / "gis/gdal/SKILL.md").write_text(skill_text, encoding="utf-8")
        else:
            (root / category / "sample").mkdir(parents=True, exist_ok=True)
            (root / category / "sample/SKILL.md").write_text(
                "---\nname: sample\ndescription: \"Use when testing " + category + " sample.\"\nlicense: MIT\n"
                "metadata:\n  category: " + category + "\n  tags: \"one, two, three, four, five\"\n---\n## 概述\n\n示例\n",
                encoding="utf-8",
            )
            rows.append("| [sample](./sample/SKILL.md) | " + category + " 示例 |")
        (root / category).mkdir(parents=True, exist_ok=True)
        (root / category / "SKILL.md").write_text(
            "---\nname: " + category + "\ndescription: \"Use when browsing " + category + " skills. Index of 1 skills.\"\n"
            "license: MIT\nmetadata:\n  category: " + category + "\n  tags: \"gis, cad, csharp, ai, iot\"\n---\n" + "\n".join(rows) + "\n",
            encoding="utf-8",
        )


class ExtractKeywordsTests(unittest.TestCase):
    def test_topics_prefer_headings_code_and_bold(self):
        body = "## 概述\n\n普通正文提到 `ogr2ogr` 和 **重投影**。\n## 典型工作流\n\n裁剪 切片\n"
        topics, mentions = build.extract_keywords(body)
        self.assertIn("ogr2ogr", topics)
        self.assertIn("重投", topics)
        self.assertIn("投影", topics)
        self.assertIn("概述", topics)
        self.assertNotIn("普通", topics)
        self.assertIn("普通", mentions)

    def test_keyword_limit(self):
        topics, mentions = build.extract_keywords("## " + " ".join("term" + str(i) for i in range(200)), limit=3)
        self.assertEqual(len(topics), 3)


class FrontmatterTests(unittest.TestCase):
    def test_parse_scalars_and_metadata(self):
        lines = [
            "name: gdal",
            "description: \"Use when \\\"quoted\\\" and C:\\\\path\"",
            "license: MIT",
            "metadata:",
            "  category: gis",
            "  tags: 'gdal, raster, vector, cli, conversion'",
        ]
        fields, metadata = build.parse_frontmatter(lines, Path("x"))
        self.assertEqual(fields["name"], "gdal")
        self.assertEqual(fields["description"], 'Use when "quoted" and C:\\path')
        self.assertEqual(metadata["tags"], "gdal, raster, vector, cli, conversion")

    def test_duplicate_and_malformed_keys_fail(self):
        with self.assertRaises(build.BuildError):
            build.parse_frontmatter(["name: a", "name: b"], Path("x"))
        with self.assertRaises(build.BuildError):
            build.parse_frontmatter(["metadata:", "  category: gis", "  category: cad"], Path("x"))
        with self.assertRaises(build.BuildError):
            build.parse_frontmatter(["metadata: {category: gis}"], Path("x"))


class CliTests(unittest.TestCase):
    def test_build_and_check_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_fixture(root)
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build-index.py"), str(root), "--check"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            built = subprocess.run([sys.executable, str(ROOT / "scripts/build-index.py"), str(root)], capture_output=True, text=True)
            self.assertEqual(built.returncode, 0, built.stderr)
            checked = subprocess.run([sys.executable, str(ROOT / "scripts/build-index.py"), str(root), "--check"], capture_output=True, text=True)
            self.assertEqual(checked.returncode, 0, checked.stderr)
            payload = json.loads((root / "index/skills.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["total"], 8)
            gdal = next(item for item in payload["skills"] if item["name"] == "gdal")
            self.assertEqual(gdal["keywords"][0], "ogr2ogr")
            self.assertIn("ogr2ogr", gdal["keywords"])
            self.assertIn("gdal", (root / "index/CATALOG.md").read_text(encoding="utf-8"))
            tags_text = (root / "index/TAGS.md").read_text(encoding="utf-8")
            for tag in ("gdal", "raster", "vector", "cli", "conversion"):
                self.assertIn("| `" + tag + "` | gdal |", tags_text)

    def test_missing_category_row_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_fixture(root, category_row="| [other](./other/SKILL.md) | 错 |")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build-index.py"), str(root)], capture_output=True, text=True, encoding="utf-8", errors="replace")
            self.assertEqual(result.returncode, 1)
            self.assertIn("misses skills", result.stderr)

    def test_duplicate_frontmatter_in_skill_fails_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_fixture(root, skill_text="---\nname: gdal\nname: gdal\ndescription: \"Use when x\"\nlicense: MIT\nmetadata:\n  category: gis\n  tags: \"gdal, raster, vector, cli, conversion\"\n---\n## 概述\n")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build-index.py"), str(root)], capture_output=True, text=True, encoding="utf-8", errors="replace")
            self.assertEqual(result.returncode, 1)
            self.assertIn("duplicate frontmatter field", result.stderr)

    def test_repository_index_is_current(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/build-index.py"), str(ROOT), "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
