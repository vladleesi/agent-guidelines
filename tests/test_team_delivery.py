import errno
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
HOSTS = {
    "codex": (".codex/agents", ".agents/skills", "toml"),
    "claude": (".claude/agents", ".claude/skills", "md"),
}
MODELS = {
    "architect": ("gpt-6.2-astra", "opus", "high"),
    "implementer": ("gpt-6.2-sol", "sonnet", "medium"),
    "reviewer": ("gpt-6.2-astra", "opus", "high"),
}
TEAM_SKILLS = ("deliver-change", "verify-change")


def tree_files(root):
    return {
        path.relative_to(root): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }


class TeamDeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.source = Path(temporary.name) / "pinned source"
        cls.source.mkdir()
        for name in ("adapters", "skills"):
            shutil.copytree(ROOT / name, cls.source / name)
        (cls.source / "scripts").mkdir()
        for name in ("scripts/install-team.py", "scripts/sync.py", "LICENSE"):
            shutil.copyfile(ROOT / name, cls.source / name)
        subprocess.run(["git", "init", "-q"], cwd=cls.source, check=True)
        subprocess.run(["git", "add", "."], cwd=cls.source, check=True)
        subprocess.run(
            [
                "git", "-c", "user.name=Team Installer Tests",
                "-c", "user.email=installer@example.invalid",
                "-c", "commit.gpgsign=false", "-c", "core.hooksPath=.git/no-fixture-hooks",
                "commit", "-qm", "Pinned fixture",
            ],
            cwd=cls.source,
            check=True,
        )
        cls.source_commit = subprocess.check_output(
            ["git", "-C", str(cls.source), "rev-parse", "HEAD"], text=True
        ).strip()

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name)
        self.project = self.workspace / "project with spaces"
        self.project.mkdir()
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)

    def install(self, *hosts, cwd=None, source_commit=None, preexec_fn=None):
        return subprocess.run(
            [
                sys.executable, "-B", str(self.source / "scripts/install-team.py"),
                source_commit or self.source_commit, *hosts,
            ],
            cwd=cwd or self.project,
            text=True,
            capture_output=True,
            preexec_fn=preexec_fn,
        )

    def check_host(self, project, host):
        agents_dir, skills_dir, extension = HOSTS[host]
        for skill in TEAM_SKILLS:
            self.assertEqual(
                tree_files(ROOT / "skills" / skill),
                tree_files(project / skills_dir / skill),
            )
        for role, (codex_model, claude_model, effort) in MODELS.items():
            profile_name = f"change-{role}.{extension}"
            profile = project / agents_dir / profile_name
            self.assertEqual(
                (ROOT / "adapters" / host / profile_name).read_bytes(),
                profile.read_bytes(),
            )
            text = profile.read_text(encoding="utf-8")
            if host == "codex":
                config = tomllib.loads(text)
                prompt = config["developer_instructions"]
                self.assertEqual(codex_model, config["model"])
                self.assertEqual(effort, config["model_reasoning_effort"])
            else:
                _, frontmatter, prompt = text.split("---", maxsplit=2)
                config = dict(
                    line.split(": ", maxsplit=1)
                    for line in frontmatter.strip().splitlines()
                )
                self.assertEqual(claude_model, config["model"])
                self.assertEqual(effort, config["effort"])
                if role != "implementer":
                    self.assertEqual("Write, Edit, NotebookEdit", config["disallowedTools"])
            self.assertEqual(f"change-{role}", config["name"])
            role_file = f"{skills_dir}/deliver-change/references/roles/{role}.md"
            self.assertIn(role_file, prompt)
            self.assertTrue((project / role_file).is_file())

        deliver = project / skills_dir / "deliver-change"
        verify = project / skills_dir / "verify-change"
        skill_text = (deliver / "SKILL.md").read_text(encoding="utf-8")
        workflow_target = re.search(r"\[team delivery\]\(([^)]+)\)", skill_text)[1]
        workflow = deliver / workflow_target
        handoffs = re.findall(
            r"\]\((roles/[^)]+)\)", workflow.read_text(encoding="utf-8")
        )
        self.assertEqual([f"roles/{role}.md" for role in MODELS], handoffs)
        reviewer = workflow.parent / handoffs[-1]
        verifier_target = re.search(
            r"\]\(([^)]+/verify-change/SKILL\.md)\)",
            reviewer.read_text(encoding="utf-8"),
        )[1]
        self.assertEqual(
            (verify / "SKILL.md").resolve(),
            (reviewer.parent / verifier_target).resolve(),
        )

    def test_install_both_hosts_preserves_existing_profiles(self):
        existing_profile = self.project / ".codex/agents/custom.toml"
        existing_profile.parent.mkdir(parents=True)
        existing_profile.write_bytes(b"an existing profile\n")
        result = self.install()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(b"an existing profile\n", existing_profile.read_bytes())
        self.assertEqual(
            (ROOT / "LICENSE").read_bytes(),
            (self.project / "AGENT-GUIDELINES-LICENSE").read_bytes(),
        )
        for host in HOSTS:
            with self.subTest(host=host):
                self.check_host(self.project, host)

    def test_install_one_host_leaves_the_other_unconfigured(self):
        for selected, other in (("codex", "claude"), ("claude", "codex")):
            with self.subTest(host=selected):
                project = self.project / selected
                project.mkdir()
                subprocess.run(["git", "init", "-q", str(project)], check=True)
                result = self.install(selected, cwd=project)
                self.assertEqual(0, result.returncode, result.stderr)
                self.check_host(project, selected)
                for path in HOSTS[other][:2]:
                    self.assertFalse((project / path).exists())

    def test_existing_team_profile_stops_install_before_copy(self):
        existing_profile = self.project / ".claude/agents/change-reviewer.md"
        existing_profile.parent.mkdir(parents=True)
        existing_profile.write_bytes(b"locally customized profile\n")
        result = self.install("both")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("change-reviewer.md", result.stderr)
        self.assertEqual(b"locally customized profile\n", existing_profile.read_bytes())
        self.assertFalse((self.project / ".codex").exists())
        self.assertFalse((self.project / ".claude/skills").exists())

    def test_symlinked_host_directory_stops_install_before_copy(self):
        outside = self.workspace / "outside"
        outside.mkdir()
        (self.project / ".claude").symlink_to(outside, target_is_directory=True)
        result = self.install("both")
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".claude", result.stderr)
        self.assertEqual([], list(outside.iterdir()))
        self.assertFalse((self.project / ".codex").exists())

    def test_install_rejects_wrong_source_commit_before_copy(self):
        result = self.install("codex", source_commit="0" * len(self.source_commit))
        self.assertNotEqual(0, result.returncode)
        self.assertIn("verified full commit", result.stderr)
        self.assertFalse((self.project / ".codex").exists())

    def test_install_from_nested_directory_leaves_project_unchanged(self):
        nested = self.project / "nested"
        nested.mkdir()
        result = self.install("codex", cwd=nested)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("consumer repository root", result.stderr)
        self.assertFalse((self.project / ".codex").exists())
        self.assertFalse((nested / ".codex").exists())

    def test_install_ignores_modified_and_untracked_source_files(self):
        publisher_profile = self.source / "adapters/codex/change-architect.toml"
        original = publisher_profile.read_bytes()
        self.addCleanup(publisher_profile.write_bytes, original)
        publisher_profile.write_bytes(b"working-tree change")
        publisher_skill = self.source / "skills/deliver-change/SKILL.md"
        self.addCleanup(publisher_skill.write_bytes, publisher_skill.read_bytes())
        publisher_skill.write_bytes(b"working-tree change")
        extra = publisher_skill.parent / "extra.md"
        self.addCleanup(extra.unlink)
        extra.write_text("Untracked data", encoding="utf-8")
        result = self.install("codex")
        self.assertEqual(0, result.returncode, result.stderr)
        self.check_host(self.project, "codex")

    def test_install_reuses_identical_files_after_partial_install(self):
        relative = ".claude/skills/deliver-change/references/roles/architect.md"
        installed = self.project / relative
        installed.parent.mkdir(parents=True)
        installed.write_bytes(
            (ROOT / "skills/deliver-change/references/roles/architect.md").read_bytes()
        )
        unchanged = installed.stat().st_mtime_ns
        for _ in range(2):
            result = self.install("claude")
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual(unchanged, installed.stat().st_mtime_ns)
            self.check_host(self.project, "claude")

    @unittest.skipUnless(os.name == "posix", "requires POSIX file size limits")
    def test_install_retries_after_write_is_interrupted(self):
        import resource

        def limit_write():
            resource.setrlimit(resource.RLIMIT_FSIZE, (512, 512))

        self.assertGreater((ROOT / "LICENSE").stat().st_size, 512)
        interrupted = self.install("codex", preexec_fn=limit_write)
        self.assertNotEqual(0, interrupted.returncode)
        self.assertIn(os.strerror(errno.EFBIG), interrupted.stderr)
        self.assertEqual([".git"], [path.name for path in self.project.iterdir()])

        retried = self.install("codex")
        self.assertEqual(0, retried.returncode, retried.stderr)
        self.assertEqual(
            (ROOT / "LICENSE").read_bytes(),
            (self.project / "AGENT-GUIDELINES-LICENSE").read_bytes(),
        )
        self.check_host(self.project, "codex")


if __name__ == "__main__":
    unittest.main()
