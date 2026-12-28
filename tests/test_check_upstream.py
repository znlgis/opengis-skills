from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from helpers import ROOT, load_script

upstream = load_script("check-upstream")


class CompareTests(unittest.TestCase):
    def test_precision_compare(self):
        self.assertEqual(upstream.compare("3.13.3", (3, 13, 4)), "behind")
        self.assertEqual(upstream.compare("3.13.3", (3, 13, 3)), "current")
        self.assertEqual(upstream.compare("3.13.3", (3, 13, 3, 0)), "current")
        self.assertEqual(upstream.compare("3.13.4", (3, 13, 3)), "ahead")
        self.assertEqual(upstream.compare(None, (1, 2)), "unknown")

    def test_claimed_version_prefers_explicit_header(self):
        head = "**最新版本：** 1.2.3（截至 2026-11）\nNode 24.16.0\n**版本：** 9.9.9\n"
        self.assertEqual(upstream.find_claimed_version(head), "1.2.3")

    def test_repo_prefers_matching_name(self):
        head = "https://github.com/other/project https://github.com/org/gdal"
        self.assertEqual(upstream.find_repo(head, "gdal"), "org/gdal")


class LatestTagTests(unittest.TestCase):
    def _ls_remote(self, refs):
        payload = "\n".join("deadbeef\trefs/tags/" + tag for tag in refs) + "\n"
        return subprocess.CompletedProcess(["git"], 0, stdout=payload, stderr="")

    def test_prerelease_and_noisy_tags_are_skipped(self):
        refs = ["v1.0.0", "v1.1.0-rc1", "v1.2.0", "v1.3.0-merge", "v1.4.0-dump1"]
        with mock.patch.object(upstream.subprocess, "run", return_value=self._ls_remote(refs)):
            version, tag = upstream.latest_tag("org/repo", 5)
        self.assertEqual(version, (1, 2, 0))
        self.assertEqual(tag, "v1.2.0")

    def test_all_noisy_returns_ambiguous(self):
        refs = ["v1.3.0-merge", "openscad-2026.10-TEST4"]
        with mock.patch.object(upstream.subprocess, "run", return_value=self._ls_remote(refs)):
            version, tag = upstream.latest_tag("org/repo", 5)
        self.assertIsNone(version)
        self.assertTrue(tag.startswith("ambiguous tag"), tag)

    def test_no_tags(self):
        with mock.patch.object(upstream.subprocess, "run", return_value=self._ls_remote([])):
            version, tag = upstream.latest_tag("org/repo", 5)
        self.assertIsNone(version)
        self.assertEqual(tag, "no stable version tags")

    def test_kicad_development_minor_is_ignored(self):
        refs = ["10.0.8", "10.0.9", "10.99.0", "11.0.0-rc1", "10.99.1"]
        with mock.patch.object(upstream.subprocess, "run", return_value=self._ls_remote(refs)):
            version, tag = upstream.latest_tag("KiCad/kicad-source-mirror", 5)
        self.assertEqual(version, (10, 0, 9))
        self.assertEqual(tag, "10.0.9")


class RegistryTests(unittest.TestCase):
    def test_npm(self):
        with mock.patch.object(upstream, "_get_json", return_value={"version": "5.1.164"}):
            self.assertEqual(upstream.registry_latest("npm", "omo-ai", 5), ((5, 1, 164), "5.1.164"))

    def test_pypi(self):
        with mock.patch.object(upstream, "_get_json", return_value={"info": {"version": "3.15.0"}}):
            self.assertEqual(upstream.registry_latest("pypi", "geolibre", 5), ((3, 15, 0), "3.15.0"))

    def test_nuget_skips_prereleases(self):
        payload = {"versions": ["4.4.0", "4.4.1", "4.4.2", "5.0.0-beta.1"]}
        with mock.patch.object(upstream, "_get_json", return_value=payload):
            self.assertEqual(upstream.registry_latest("nuget", "Serilog", 5), ((4, 4, 2), "4.4.2"))

    def test_maven_parses_metadata(self):
        xml = "<metadata><versions><version>2.2.4</version><version>2.3.1-RC1</version></versions></metadata>"
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = xml.encode("utf-8")
        with mock.patch.object(upstream.urllib.request, "urlopen", return_value=response):
            self.assertEqual(
                upstream.registry_latest("maven", "com.esri.geometry:esri-geometry-api", 5),
                ((2, 2, 4), "2.2.4"),
            )

    def test_unknown_registry_is_reported(self):
        version, message = upstream.registry_latest("crates", "x", 5)
        self.assertIsNone(version)
        self.assertIn("unknown registry", message)


class CheckOneTests(unittest.TestCase):
    def test_known_benign_is_marked(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill_dir = root / "csharp/sqlsugar"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: sqlsugar\n---\n**最新版本：** 5.1.4.221（截至 2026-11）\n"
                "https://github.com/DotNetNext/SqlSugar\n",
                encoding="utf-8",
            )
            skill = {"skill": "csharp/sqlsugar", "name": "sqlsugar", "path": str(skill_dir / "SKILL.md")}
            with mock.patch.object(upstream, "latest_tag", return_value=((5, 9, 1), "v5.9.1")):
                row = upstream.check_one(skill, 5)
        self.assertEqual(row["status"], "known-benign")
        self.assertIn("reason", row)

    def test_declared_registry_overrides_repo_tags(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "ai/oh-my-openagent"
            skill_dir.mkdir(parents=True)
            path = skill_dir / "SKILL.md"
            path.write_text(
                "---\nname: oh-my-openagent\n---\n**最新版本：** 5.1.164（截至 2026-12）\n"
                "https://github.com/code-yeongyu/oh-my-openagent\n",
                encoding="utf-8",
            )
            skill = {"skill": "ai/oh-my-openagent", "name": "oh-my-openagent", "path": str(path)}
            declared = {"ai/oh-my-openagent": {"npm": "omo-ai"}}
            with mock.patch.object(upstream, "registry_latest", return_value=((5, 1, 164), "5.1.164")) as reg:
                with mock.patch.object(upstream, "latest_tag", side_effect=AssertionError("tag check should not run")):
                    row = upstream.check_one(skill, 5, declared=declared)
        reg.assert_called_once()
        self.assertEqual(row["status"], "current")
        self.assertEqual(row["source"], "npm:omo-ai")


class CliTests(unittest.TestCase):
    def test_audit_passes_on_repository(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/check-upstream.py"), str(ROOT), "--audit"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 undeclared", result.stdout)

    def test_only_without_matches_fails(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/check-upstream.py"), str(ROOT), "--only", "nothing/here"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("no skills matched", result.stderr)

    def test_invalid_arguments_fail_cleanly(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/check-upstream.py"), str(ROOT), "--workers", "0"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("--workers", result.stderr)


if __name__ == "__main__":
    unittest.main()
