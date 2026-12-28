from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, load_script

find = load_script("find-skill")


def entry(name, category="gis", tags=None, zh="", description="", keywords=None, mentions=None, path=None):
    return {
        "name": name,
        "category": category,
        "path": path or (category + "/" + name + "/SKILL.md"),
        "tags": tags or [name, "gis"],
        "zh": zh,
        "description": description or ("Use when working with " + name + " geospatial data and maps."),
        "keywords": keywords or [],
        "mentions": mentions or [],
    }


ENTRIES = [
    entry("gdal", tags=["gdal", "raster", "vector"], zh="GDAL 栅格矢量命令行", keywords=["gdal", "ogr2ogr", "gdal_translate", "translate", "栅格", "裁剪", "重投影"]),
    entry("shapely", tags=["shapely", "geometry"], zh="Python 几何对象与运算", keywords=["shapely", "geojson", "缓冲区", "叠加", "并集"]),
    entry("openlayers", tags=["openlayers", "webmap"], zh="Web 2D 地图库", keywords=["openlayers", "wmts", "图层", "瓦片"]),
    entry("geoserver", tags=["geoserver", "wms"], zh="开源地图服务器", keywords=["geoserver", "wms", "wfs", "发布"]),
    entry("ffmpeg", category="others", tags=["ffmpeg", "video"], zh="音视频转码工具", keywords=["ffmpeg", "ffprobe", "转码", "抽取音频", "音频"]),
]


class NormalizeTests(unittest.TestCase):
    def test_common_aliases(self):
        self.assertEqual(find.tokenize("C++ 几何"), ["cpp", "几何"])
        self.assertEqual(find.tokenize("C# 工程"), ["csharp", "工程"])
        self.assertEqual(find.tokenize("ASP.NET 后端")[:2], ["aspnet", "后端"])
        self.assertEqual(find.tokenize(".NET 后端")[:2], ["dotnet", "后端"])
        self.assertEqual(find.tokenize("node.js 地图")[:2], ["nodejs", "地图"])

    def test_cjk_bigrams_and_stopwords(self):
        self.assertEqual(find.cjk_terms("栅格裁剪"), ["栅格", "格裁", "裁剪"])
        self.assertEqual(find.cjk_terms("怎么"), [])
        self.assertEqual(find.cjk_terms("面"), ["面"])

    def test_compound_terms_keep_parts(self):
        terms = find.latin_terms("gdal_translate")
        self.assertIn("gdal_translate", terms)
        self.assertIn("gdal", terms)
        self.assertIn("translate", terms)


class SearchTests(unittest.TestCase):
    def test_latin_prefix_needs_six_chars_and_does_not_match_reactor(self):
        entries = [
            entry("leaflet", tags=["leaflet", "react"], zh="地图库 React 地图", keywords=["react", "地图"]),
            entry("dotnet-reactor", category="csharp", tags=["dotnet", "reactor"], zh="代码保护", keywords=["reactor"]),
        ]
        self.assertEqual(find.search(entries, "React 地图"), [])
        entries.append(entry("openlayers", tags=["webmap", "web"], zh="Web 2D 地图库", keywords=["webmap", "地图"]))
        self.assertEqual(find.search(entries, "React 地图"), [])

    def test_multi_anchor_requires_full_name_or_all_anchors(self):
        entries = [
            entry("leaflet", tags=["leaflet", "react"], zh="地图库", keywords=["react", "地图", "打包"]),
            entry("maplibre-native", tags=["map", "native"], zh="渲染引擎", keywords=["native", "打包"]),
            entry("react-native-maps", tags=["react", "native"], zh="跨端地图", keywords=["react", "native", "跨端", "地图"]),
        ]
        self.assertEqual(find.search(entries, "React Native 跨端打包"), [])

    def test_unknown_prefix_is_not_known_from_longer_word(self):
        terms = ["unity"]
        idf = {"community": 1.0}
        self.assertEqual(find.unknown_latin_tokens(terms, idf, {"community"}), ["unity"])
        self.assertEqual(find.unknown_latin_tokens(["goroutine"], {}, {"goroutines"}), [])

    def test_exact_name_and_specific_terms(self):
        results = find.search(ENTRIES, "gdal 栅格 裁剪")
        self.assertTrue(results)
        self.assertEqual(results[0][0]["name"], "gdal")

    def test_unknown_alias_is_out_of_scope(self):
        results = find.search(ENTRIES, "ASP.NET")
        self.assertEqual(results, [])

    def test_unknown_latin_tool_is_out_of_scope(self):
        self.assertEqual(find.search(ENTRIES, "kafka 消息队列 消费组"), [])
        self.assertEqual(find.search(ENTRIES, "tensorflow 训练 模型"), [])
        self.assertEqual(find.search(ENTRIES, "ffmpeg kafka redis 转码"), [])

    def test_single_unknown_modifier_keeps_name_owner(self):
        results = find.search(ENTRIES, "ffmpeg 抽取音频 mp3")
        self.assertTrue(results)
        self.assertEqual(results[0][0]["name"], "ffmpeg")

    def test_unknown_modifier_without_name_owner_is_rejected(self):
        self.assertEqual(find.search(ENTRIES, "kafka 抽取音频"), [])

    def test_unknown_compound_with_known_parts_still_matches(self):
        results = find.search(ENTRIES, "gdal_translate")
        self.assertTrue(results)
        self.assertEqual(results[0][0]["name"], "gdal")

    def test_tag_and_category_filters(self):
        self.assertEqual([r[0]["name"] for r in find.search(ENTRIES, "", category="gis")], ["gdal", "geoserver", "openlayers", "shapely"])
        self.assertEqual([r[0]["name"] for r in find.search(ENTRIES, "", tag="wms")], ["geoserver"])
        self.assertEqual(find.search(ENTRIES, "", category="cad"), [])

    def test_single_generic_term_is_rejected(self):
        self.assertEqual(find.search(ENTRIES, "配置"), [])

    def test_render_respects_output_budget(self):
        results = [(entry("skill-" + str(i), zh="很长的简介" * 20, tags=["gdal", "a", "b"], keywords=["gdal"]), 10.0, 1.0, ["gdal"]) for i in range(20)]
        output = find.render(results, "gdal", limit=20)
        self.assertLessEqual(len(output), find.MAX_OUTPUT_CHARS)
        self.assertIn("已截断", output)

    def test_explain_uses_search_terms(self):
        text = find.explain(ENTRIES, "kafka 消息队列", [])
        self.assertIn("out-of-scope latin tokens: kafka", text)


class CliTests(unittest.TestCase):
    def test_limit_must_be_positive(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/find-skill.py"), "--limit", "0", "gdal"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("must be >= 1", result.stderr)

    def test_json_output_limited(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/find-skill.py"), "--json", "--limit", "2", "gdal"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertLessEqual(len(payload), 2)
        self.assertIn("score", payload[0])

    def test_missing_or_broken_index_is_reported_without_traceback(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index").mkdir()
            (root / "index/skills.json").write_text("{not json", encoding="utf-8")
            with self.assertRaises(ValueError):
                find.load_entries(root)
            (root / "index/skills.json").write_text("{\"skills\": 3}", encoding="utf-8")
            with self.assertRaises(ValueError):
                find.load_entries(root)
            self.assertIsNone(find.load_entries(root / "absent"))

    def test_empty_query_without_filters_fails(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/find-skill.py")],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("give a keyword", result.stderr)


if __name__ == "__main__":
    unittest.main()
