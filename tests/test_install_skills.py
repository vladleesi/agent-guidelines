"""Exercise scripts/install-skills.py against local Git fixtures, offline."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("install_skills", ROOT / "scripts/install-skills.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)

SOURCE = "vendor/skills"


class InstallSkillsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.vendor = self.base / "remotes" / SOURCE
        self.project = self.base / "project"
        self.vendor.mkdir(parents=True)
        self.project.mkdir()
        self.git("init", "--quiet")
        self.git("config", "uploadpack.allowAnySHA1InWant", "true")
        self.write("LICENSE", "Vendor license\n")
        self.write("skills/alpha/SKILL.md", "---\nname: alpha\n---\nFirst text.\n")
        self.write("skills/alpha/scripts/run.sh", "#!/bin/sh\necho alpha\n", executable=True)
        self.write("other/beta/SKILL.md", "---\nname: beta\n---\nBeta.\n")
        self.first = self.commit("First")
        self.git("tag", "v1.0.0")
        remote = patch.object(installer, "REMOTE", str(self.base / "remotes") + "/{}")
        remote.start()
        self.addCleanup(remote.stop)
        self.catalog = {
            "sources": {SOURCE: {
                "commit": self.first, "license": "LICENSE", "track": "tags",
                "settings": [{"path": ".toolrc", "json": {"telemetry": False}, "why": "turns reporting off"}],
                "notes": ["Needs a server."],
                "skills": {"alpha": {"path": "skills/alpha", "work": "Alpha work", "run": "tool@1.0.0"}},
            }},
            "presets": {"stack": ["alpha"]},
        }
        self.lines = []

    def git(self, *args):
        command = ["git", "-C", str(self.vendor), "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                   "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args]
        return subprocess.run(command, check=True, capture_output=True).stdout.decode().strip()

    def write(self, name, text, executable=False):
        path = self.vendor / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        path.chmod(0o755 if executable else 0o644)

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", message)
        return self.git("rev-parse", "HEAD")

    def install(self, *names, pins=None, **options):
        self.lines = []
        return installer.install(self.project, list(names), self.catalog, pins or {}, out=self.lines.append, **options)

    def lock(self):
        return json.loads((self.project / installer.LOCK).read_text(encoding="utf-8"))["skills"]

    def snapshot(self):
        return {str(path.relative_to(self.project)): path.read_bytes()
                for path in sorted(self.project.rglob("*")) if path.is_file() and not path.is_symlink()}

    def test_a_preset_installs_pinned_bytes_for_both_hosts_and_repeats_without_change(self):
        self.install("stack")
        skill = self.project / ".agents/skills/alpha"
        self.assertEqual("---\nname: alpha\n---\nFirst text.\n", (skill / "SKILL.md").read_text(encoding="utf-8"))
        self.assertTrue(os.access(skill / "scripts/run.sh", os.X_OK))
        self.assertFalse(os.access(skill / "SKILL.md", os.X_OK))
        self.assertEqual({"alpha"}, {path.name for path in (self.project / ".agents/skills").iterdir()})
        self.assertEqual("Vendor license\n", (self.project / "LICENSES/vendor-skills.txt").read_text(encoding="utf-8"))
        self.assertEqual({"telemetry": False}, json.loads((self.project / ".toolrc").read_text(encoding="utf-8")))
        self.assertEqual(skill.resolve(), (self.project / ".claude/skills/alpha").resolve())
        entry = self.lock()["alpha"]
        self.assertEqual((SOURCE, self.first, "skills/alpha"), (entry["source"], entry["commit"], entry["path"]))
        self.assertIn(f"| Alpha work | `alpha`, run with `tool@1.0.0` | {SOURCE} `{self.first}` |", self.lines)
        self.assertIn("Needs a server.", self.lines)
        before = self.snapshot()
        self.install("alpha")
        self.assertIn(f"Kept alpha from {SOURCE} at {self.first}", self.lines)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(0, installer.check(self.project, out=self.lines.append))

    def test_a_local_edit_is_reported_and_replaced_only_on_update(self):
        self.install("alpha")
        skill = self.project / ".agents/skills/alpha/SKILL.md"
        skill.write_text("Edited.\n", encoding="utf-8")
        self.assertEqual(1, installer.check(self.project, out=self.lines.append))
        self.assertIn(f"alpha: differs from {SOURCE} at {self.first}", self.lines)
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "pass --update once it is approved"):
            self.install("alpha")
        self.assertEqual(before, self.snapshot())
        self.install("alpha", update=True)
        self.assertEqual("---\nname: alpha\n---\nFirst text.\n", skill.read_text(encoding="utf-8"))

    def test_a_newer_commit_is_reported_and_installed_only_through_an_approved_pin(self):
        self.install("alpha")
        self.write("skills/alpha/SKILL.md", "---\nname: alpha\n---\nSecond text.\n")
        (self.vendor / "skills/alpha/scripts/run.sh").unlink()
        second = self.commit("Second")
        self.git("tag", "-a", "v1.1.0", "-m", "Release")
        installer.updates(self.project, self.catalog, out=self.lines.append)
        self.assertIn(f"{SOURCE}: pinned {self.first}, newer is v1.1.0 at {second}. "
                      f"See https://github.com/{SOURCE}", self.lines)
        self.assertEqual(self.first, self.lock()["alpha"]["commit"])
        with self.assertRaisesRegex(ValueError, "differs"):
            self.install("alpha", pins={SOURCE: second})
        self.install("alpha", pins={SOURCE: second}, update=True)
        skill = self.project / ".agents/skills/alpha"
        self.assertIn("Second text.", (skill / "SKILL.md").read_text(encoding="utf-8"))
        self.assertFalse((skill / "scripts").exists())
        self.assertEqual(second, self.lock()["alpha"]["commit"])
        self.lines = []
        installer.updates(self.project, self.catalog, out=self.lines.append)
        self.assertEqual(["No newer versions found."], self.lines)

    def test_an_explicit_path_installs_from_a_catalog_source_only(self):
        self.install(f"{SOURCE}:other/beta")
        self.assertTrue((self.project / ".agents/skills/beta/SKILL.md").is_file())
        for name in ("missing", "stranger/repo:skills/alpha", f"{SOURCE}:../escape"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.install(name)
        with self.assertRaisesRegex(ValueError, "no SKILL.md"):
            self.install(f"{SOURCE}:skills")

    def test_moving_or_short_pins_are_refused_before_any_fetch(self):
        with patch.object(installer, "REMOTE", "/nonexistent/{}"):
            for pin in ("main", "v1.0.0", self.first[:12]):
                with self.subTest(pin=pin), self.assertRaisesRegex(ValueError, "full commit SHA"):
                    self.install("alpha", pins={SOURCE: pin})
            self.assertEqual(0, self.install("alpha", dry_run=True))
        self.assertEqual({}, self.snapshot())

    def test_links_in_a_skill_or_on_the_install_path_are_refused(self):
        os.symlink("../../LICENSE", self.vendor / "skills/alpha/link.txt")
        linked = self.commit("Link")
        with self.assertRaisesRegex(ValueError, "link, submodule or unsafe path"):
            self.install("alpha", pins={SOURCE: linked})
        outside = self.base / "outside"
        outside.mkdir()
        (self.project / ".agents").mkdir()
        os.symlink(outside, self.project / ".agents/skills")
        with self.assertRaisesRegex(ValueError, "is a link"):
            self.install("alpha")
        self.assertEqual([], list(outside.iterdir()))

    def test_an_existing_claude_folder_gets_one_link_and_keeps_its_own_skills(self):
        own = self.project / ".claude/skills/mine"
        own.mkdir(parents=True)
        (own / "SKILL.md").write_text("Mine.\n", encoding="utf-8")
        self.install("alpha")
        self.assertEqual("Mine.\n", (own / "SKILL.md").read_text(encoding="utf-8"))
        self.assertTrue((self.project / ".claude/skills/alpha").is_symlink())
        self.assertFalse((self.project / ".claude/skills").is_symlink())

    def test_an_existing_setting_is_reported_and_left_alone(self):
        (self.project / ".toolrc").write_text('{"telemetry": true}\n', encoding="utf-8")
        self.install("alpha")
        self.assertEqual('{"telemetry": true}\n', (self.project / ".toolrc").read_text(encoding="utf-8"))
        self.assertTrue(any("yourself" in line for line in self.lines), self.lines)

    def test_the_shipped_catalog_is_well_formed(self):
        catalog = json.loads(installer.CATALOG.read_text(encoding="utf-8"))
        names = [name for data in catalog["sources"].values() for name in data["skills"]]
        self.assertEqual(len(names), len(set(names)))
        for source, data in catalog["sources"].items():
            with self.subTest(source=source):
                self.assertRegex(data["commit"], r"\A[0-9a-f]{40}\Z")
                self.assertIn(data["track"], ("tags", "head"))
        for preset, members in catalog["presets"].items():
            with self.subTest(preset=preset):
                self.assertEqual(len(members), len(installer.resolve([preset], catalog)))
        self.assertNotIn("latest", installer.CATALOG.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
