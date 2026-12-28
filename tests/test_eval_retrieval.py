from __future__ import annotations

import json
import subprocess
import sys
import unittest

from helpers import ROOT, load_script

ev = load_script("eval-retrieval")


class BenchmarkDataTests(unittest.TestCase):
    def test_unique_queries_and_known_skills(self):
        queries = [q for q, _ in ev.POSITIVE] + list(ev.NEGATIVE)
        self.assertEqual(len(queries), len(set(queries)))
        known = {ev.skill_key(p) for p in [str(p.relative_to(ROOT)).replace("\\", "/") for p in ROOT.glob("*/*/SKILL.md")]}
        for _, accepted in ev.POSITIVE:
            for skill in accepted:
                self.assertIn(skill, known)

    def test_every_project_skill_has_a_positive_case(self):
        covered = {skill for _, accepted in ev.POSITIVE for skill in accepted}
        known = {ev.skill_key(p) for p in [str(p.relative_to(ROOT)).replace("\\", "/") for p in ROOT.glob("*/*/SKILL.md")]}
        missing = sorted(known - covered)
        self.assertEqual(missing, [], "skills without retrieval benchmark coverage")

    def test_report_shape_and_thresholds(self):
        report = ev.evaluate(ROOT)
        self.assertGreaterEqual(report["top1"], ev.TOP1_TARGET)
        self.assertGreaterEqual(report["top3"], ev.TOP3_TARGET)
        self.assertGreaterEqual(report["reject"], ev.REJECT_TARGET)
        self.assertLessEqual(report["chars_max"], ev.CHARS_BUDGET)
        self.assertGreater(report["chars_avg"], 0)


    def test_real_index_anchor_and_prefix_cases(self):
        find = ev.load_find_skill(ROOT)
        entries = find.load_entries(ROOT)
        top = lambda q: [item[0]["path"].rsplit("/", 1)[0] for item in find.search(entries, q)][:3]
        self.assertEqual(top("postgres 空间查询 ST_Intersects")[0], "gis/postgis")
        self.assertEqual(top("React Native 跨端打包"), [])
        self.assertEqual(top("Kubernetes Operator 自定义资源"), [])
        self.assertEqual(top("Unity 3D 游戏 物理引擎"), [])
        self.assertEqual(top("Excel VBA 宏 自动化"), [])
        self.assertEqual(top("面 叠加 求并集 GeoJSON")[0], "gis/shapely")

    def test_json_cli_reports_passed(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/eval-retrieval.py"), str(ROOT), "--json"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["passed"])
        self.assertIn("thresholds", payload)
        self.assertEqual(payload["positive"], len(ev.POSITIVE))
        self.assertEqual(payload["negative"], len(ev.NEGATIVE))


if __name__ == "__main__":
    unittest.main()