import errno
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
HOSTS = {
    "codex": (".codex/agents", ".agents/skills", "toml"),
    "claude": (".claude/agents", ".claude/skills", "md"),
}
MODELS = {
    "architect": ("gpt-6.3-astra", "claude-opus-5-6", "high"),
    "implementer": ("gpt-6.2-sol", "claude-sonnet-5-6", "high"),
    "reviewer": ("gpt-6.3-astra", "claude-opus-5-6", "high"),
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
        procedure = workflow.read_text(encoding="utf-8")
        handoffs = re.findall(r"\]\((roles/[^)]+)\)", procedure)
        self.assertEqual([
            "roles/architect.md",
            "roles/reviewer.md#before-implementation",
            "roles/implementer.md",
            "roles/reviewer.md#candidate-review",
        ], handoffs)
        steps = " ".join(procedure.split())
        self.assertIn(f"Only for high-risk changes, ask a [Reviewer]({handoffs[1]})", steps)
        self.assertIn(f"Always start a [new Reviewer]({handoffs[3]})", steps)
        reviewer = workflow.parent / "roles/reviewer.md"
        contract = reviewer.read_text(encoding="utf-8")
        before, candidate = contract.split("\n## Candidate review\n")
        self.assertIn("\n## Before implementation\n", before)
        self.assertNotIn("verify-change/SKILL.md", before)
        verifier_target = re.search(
            r"\]\(([^)]+/verify-change/SKILL\.md)\)", candidate,
        )[1]
        self.assertEqual(
            (verify / "SKILL.md").resolve(),
            (reviewer.parent / verifier_target).resolve(),
        )

    def check_shared_skills(self, project):
        for host in HOSTS:
            self.check_host(project, host)
        self.assertEqual(
            {project / ".agents/skills" / name / "SKILL.md" for name in TEAM_SKILLS},
            set(project.rglob("SKILL.md")),
        )
        for skill in TEAM_SKILLS:
            canonical = project / ".agents/skills" / skill
            self.assertFalse(canonical.is_symlink())
            self.assertTrue(canonical.samefile(project / ".claude/skills" / skill))

    def legacy_copies(self):
        for skill in TEAM_SKILLS:
            shutil.copytree(ROOT / "skills" / skill, self.project / ".claude/skills" / skill)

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
        self.check_shared_skills(self.project)

    def test_default_links_only_team_skills_and_keeps_local_skills_private(self):
        for host in HOSTS:
            local = self.project / HOSTS[host][1] / host / "SKILL.md"
            local.parent.mkdir(parents=True)
            local.write_text(host, encoding="utf-8")
        for args in (("both",), (), ("both", "--link-claude-skills")):
            result = self.install(*args)
            self.assertEqual(0, result.returncode, result.stderr)
            for host in HOSTS:
                folder = self.project / HOSTS[host][1]
                self.assertEqual({*TEAM_SKILLS, host}, {item.name for item in folder.iterdir()})
                self.assertEqual(host, (folder / host / "SKILL.md").read_text(encoding="utf-8"))
                for name in TEAM_SKILLS:
                    self.assertEqual(host == "claude", (folder / name).is_symlink())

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

    def test_single_host_ignores_redirected_directories_of_the_other_host(self):
        outside = self.workspace / "outside"
        shutil.copytree(ROOT / "skills", outside / "skills")
        before = tree_files(outside)
        (self.project / ".claude").symlink_to(outside, target_is_directory=True)
        result = self.install("codex")
        self.assertEqual(0, result.returncode, result.stderr)
        self.check_host(self.project, "codex")
        self.assertEqual(before, tree_files(outside))

    def test_preserves_local_model_and_effort_in_both_profile_formats(self):
        overrides = {
            ".codex/agents/change-architect.toml": (b"gpt-6.3-astra", b"local-model"),
            ".claude/agents/change-architect.md": (MODELS["architect"][1].encode(), b"custom-model"),
            ".claude/agents/change-implementer.md": (MODELS["implementer"][1].encode(), b"sonnet"),
        }
        for name, (default, local) in overrides.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            source = ROOT / "adapters" / name.split("/")[0][1:] / path.name
            data = source.read_bytes()
            self.assertIn(default, data)
            path.write_bytes(data.replace(default, local).replace(b"high", b"xhigh"))
        before = {name: (self.project / name).read_bytes() for name in overrides}
        for _ in range(2):
            result = self.install()
            self.assertEqual(0, result.returncode, result.stderr)
            for name in overrides:
                self.assertEqual(before[name], (self.project / name).read_bytes())
        self.assertTrue((self.project / ".claude/skills/verify-change/SKILL.md").is_file())

    def test_overrides_cannot_hide_changes_to_permissions_or_instructions(self):
        model = f"model: {MODELS['architect'][1]}".encode()
        cases = (
            ("claude", "md", b"disallowedTools: Write, Edit, NotebookEdit", b"tools: Write"),
            ("claude", "md", model, model + b"\nmodel: other"),
            ("claude", "md", model, b"model: |"),
            ("claude", "md", model, b"model:"),
            ("codex", "toml", b"developer_instructions", b"other_instructions"),
            ("codex", "toml", b'model = "gpt-6.3-astra"', b'model = 2'),
        )
        for host, extension, old, new in cases:
            with self.subTest(new=new):
                name = f"change-architect.{extension}"
                path = self.project / f".{host}/agents" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                data = (ROOT / "adapters" / host / name).read_bytes()
                path.write_bytes(data.replace(old, new).replace(b"high", b"xhigh"))
                before = tree_files(self.project)
                result = self.install()
                self.assertNotEqual(0, result.returncode)
                self.assertIn(name, result.stderr)
                self.assertEqual(before, tree_files(self.project))
                path.unlink()

    def test_reuses_existing_identical_mit_notice_in_licenses(self):
        notice = self.project / "LICENSES/Agent-guidelines-MIT.txt"
        notice.parent.mkdir()
        shutil.copyfile(ROOT / "LICENSE", notice)
        result = self.install()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertFalse((self.project / "AGENT-GUIDELINES-LICENSE").exists())
        self.assertEqual((ROOT / "LICENSE").read_bytes(), notice.read_bytes())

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

    def test_linked_claude_skills_share_the_codex_copies(self):
        result = self.install("both", "--link-claude-skills")
        self.assertEqual(0, result.returncode, result.stderr)
        for host in HOSTS:
            self.check_host(self.project, host)
        for skill in TEAM_SKILLS:
            link = self.project / ".claude/skills" / skill
            self.assertTrue(link.is_symlink())
            self.assertEqual(f"../../.agents/skills/{skill}", os.readlink(link))
            self.assertEqual((self.project / ".agents/skills" / skill).resolve(), link.resolve())

    def test_linked_install_resumes_with_a_missing_target_and_a_missing_link(self):
        link = self.project / ".claude/skills/deliver-change"
        link.parent.mkdir(parents=True)
        link.symlink_to("../../.agents/skills/deliver-change", target_is_directory=True)
        unchanged = link.lstat().st_mtime_ns
        for _ in range(2):
            result = self.install("--link-claude-skills")
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual(unchanged, link.lstat().st_mtime_ns)
            self.check_host(self.project, "claude")

    def test_linked_install_rejects_noncanonical_link_before_copy(self):
        link = self.project / ".claude/skills/verify-change"
        link.parent.mkdir(parents=True)
        target = "../../.agents/./skills/verify-change"
        link.symlink_to(target, target_is_directory=True)
        result = self.install("both", "--link-claude-skills")
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".claude/skills/verify-change", result.stderr)
        self.assertEqual(target, os.readlink(link))
        self.assertEqual([".claude", ".git"], sorted(path.name for path in self.project.iterdir()))

    def test_linked_install_rejects_redirected_skill_roots(self):
        outside = self.workspace / "outside"
        outside.mkdir()
        for host in HOSTS:
            with self.subTest(host=host):
                skills = self.project / HOSTS[host][1]
                skills.parent.mkdir()
                skills.symlink_to(outside, target_is_directory=True)
                result = self.install("both", "--link-claude-skills")
                self.assertNotEqual(0, result.returncode)
                self.assertIn(HOSTS[host][1], result.stderr)
                self.assertFalse((self.project / "AGENT-GUIDELINES-LICENSE").exists())
                self.assertEqual([], list(outside.iterdir()))
                skills.unlink()

    def test_upgrade_reuses_v350_links_and_repairs_missing_targets(self):
        result = self.install("--link-claude-skills")
        self.assertEqual(0, result.returncode, result.stderr)
        link = self.project / ".claude/skills/deliver-change"
        unchanged = link.lstat().st_mtime_ns
        (self.project / ".agents/skills/deliver-change/SKILL.md").unlink()
        result = self.install()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(unchanged, link.lstat().st_mtime_ns)
        self.check_shared_skills(self.project)

    def test_foreign_claude_skill_link_stops_install_before_copy(self):
        outside = self.workspace / "outside"
        outside.mkdir()
        skills = self.project / ".claude/skills"
        skills.mkdir(parents=True)
        (skills / "deliver-change").symlink_to(outside, target_is_directory=True)
        result = self.install("both", "--link-claude-skills")
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".claude/skills/deliver-change", result.stderr)
        self.assertEqual([], list(outside.iterdir()))
        self.assertFalse((self.project / ".codex").exists())
        self.assertFalse((self.project / ".agents").exists())

    def test_default_converts_v350_copies_and_survives_git_checkout(self):
        self.assertEqual(0, self.install("codex").returncode)
        self.legacy_copies()
        self.assertEqual(4, len(list(self.project.rglob("SKILL.md"))))
        subprocess.run(["git", "add", "."], cwd=self.project, check=True)
        for _ in range(2):
            result = self.install("both")
            self.assertEqual(0, result.returncode, result.stderr)
            self.check_shared_skills(self.project)
        subprocess.run(["git", "add", "."], cwd=self.project, check=True)
        checkout = self.workspace / "another checkout"
        checkout.mkdir()
        subprocess.run(
            ["git", "checkout-index", "--all", f"--prefix={checkout.as_posix()}/"],
            cwd=self.project, check=True,
        )
        self.check_shared_skills(checkout)

    def test_installing_hosts_separately_cannot_create_copies(self):
        for first, second in (("codex", "claude"), ("claude", "codex")):
            with self.subTest(first=first):
                project = self.project / first
                subprocess.run(["git", "init", "-q", str(project)], check=True)
                self.assertEqual(0, self.install(first, cwd=project).returncode)
                before = tree_files(project)
                result = self.install(second, cwd=project)
                self.assertNotEqual(0, result.returncode)
                self.assertIn("both", result.stderr)
                self.assertEqual(before, tree_files(project))
                result = self.install("both", cwd=project)
                self.assertEqual(0, result.returncode, result.stderr)
                self.check_shared_skills(project)

    def test_upgrade_preserves_modified_incomplete_and_extended_packages(self):
        self.legacy_copies()
        for case in ("missing", "modified", "symlink", "extra", "empty directory"):
            with self.subTest(case=case):
                project = self.workspace / case
                shutil.copytree(self.project, project)
                skill = project / ".claude/skills/verify-change"
                entry = skill / "SKILL.md"
                if case == "missing":
                    entry.unlink()
                elif case == "modified":
                    entry.write_bytes(b"custom verification")
                elif case == "symlink":
                    entry.unlink()
                    entry.symlink_to(ROOT / "skills/verify-change/SKILL.md")
                elif case == "extra":
                    (skill / ".local").write_bytes(b"local")
                else:
                    (skill / ".local").mkdir()
                before = tree_files(project)
                result = self.install(cwd=project)
                self.assertNotEqual(0, result.returncode)
                self.assertIn("verify-change", result.stderr)
                self.assertEqual(before, tree_files(project))
                self.assertFalse((project / ".claude/skills/deliver-change").is_symlink())
                self.assertEqual(case == "symlink", entry.is_symlink())
                self.assertEqual(case == "empty directory", (skill / ".local").is_dir())

    def test_default_does_not_expose_extra_files_in_a_codex_package(self):
        self.assertEqual(0, self.install("codex").returncode)
        private = self.project / ".agents/skills/deliver-change/references/local.md"
        private.write_bytes(b"Codex only")
        before = tree_files(self.project)
        result = self.install()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("local.md", result.stderr)
        self.assertEqual(before, tree_files(self.project))
        self.assertFalse((self.project / ".claude").exists())

    def test_migration_restores_original_if_link_creation_fails_or_target_changes(self):
        self.legacy_copies()
        path = self.project / ".claude/skills/deliver-change"
        shared = self.project / ".agents/skills/deliver-change"
        shutil.copytree(path, shared)
        with patch.object(sys, "path", [str(ROOT / "scripts"), *sys.path]):
            installer = runpy.run_path(str(ROOT / "scripts/install-team.py"))
        replace_copy = installer["replace_copy"]
        snapshot = installer["skill_snapshot"](path)
        args = (path, "../../.agents/skills/deliver-change", shared, {".": snapshot})
        before = tree_files(self.project)
        with patch("os.symlink", side_effect=PermissionError("no links")):
            with self.assertRaisesRegex(PermissionError, "no links"):
                replace_copy(*args)
        self.assertEqual(before, tree_files(self.project))
        (shared / "SKILL.md").write_bytes(b"local edit")
        before = tree_files(self.project)
        with self.assertRaisesRegex(ValueError, "changed"):
            replace_copy(*args)
        self.assertEqual(before, tree_files(self.project))
        self.assertFalse(path.is_symlink())
        self.assertEqual(set(TEAM_SKILLS), {item.name for item in path.parent.iterdir()})

    def test_interrupted_migration_reports_saved_copy_before_retry(self):
        saved = self.project / ".claude/skills/.agent-guidelines-xyz/original"
        shutil.copytree(ROOT / "skills/verify-change", saved)
        before = tree_files(self.project)
        result = self.install("both")
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".agent-guidelines-xyz/original", result.stderr)
        self.assertEqual(before, tree_files(self.project))
        saved.rename(self.workspace / "recovered")
        result = self.install("both")
        self.assertEqual(0, result.returncode, result.stderr)
        self.check_shared_skills(self.project)

    def test_git_symlink_placeholders_get_an_actionable_error(self):
        subprocess.run(["git", "config", "core.symlinks", "false"], cwd=self.project, check=True)
        placeholder = self.project / ".claude/skills/deliver-change"
        placeholder.parent.mkdir(parents=True)
        placeholder.write_bytes(b"../../.agents/skills/deliver-change")
        before = tree_files(self.project)
        result = self.install("both")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("core.symlinks", result.stderr)
        self.assertEqual(before, tree_files(self.project))

    def test_disabled_git_symlinks_stop_both_layouts_before_install(self):
        subprocess.run(["git", "config", "core.symlinks", "false"], cwd=self.project, check=True)
        for flags in ((), ("--link-claude-skills-folder",)):
            result = self.install(*flags)
            self.assertNotEqual(0, result.returncode)
            self.assertIn("core.symlinks", result.stderr)
            self.assertEqual([".git"], [path.name for path in self.project.iterdir()])
        self.assertEqual(0, self.install("claude").returncode)
        self.check_host(self.project, "claude")

    def test_linked_claude_skills_need_both_hosts(self):
        for host in HOSTS:
            with self.subTest(host=host):
                result = self.install(host, "--link-claude-skills")
                self.assertNotEqual(0, result.returncode)
                self.assertIn("needs both hosts", result.stderr)
                self.assertEqual([".git"], [path.name for path in self.project.iterdir()])

    def test_linked_claude_skills_folder_shares_the_codex_folder(self):
        result = self.install("both", "--link-claude-skills-folder")
        self.assertEqual(0, result.returncode, result.stderr)
        self.check_shared_skills(self.project)
        folder = self.project / ".claude/skills"
        self.assertTrue(folder.is_symlink())
        self.assertEqual("../.agents/skills", os.readlink(folder))
        self.assertEqual((self.project / ".agents/skills").resolve(), folder.resolve())
        local_skill = self.project / ".agents/skills/local-skill"
        local_skill.mkdir()
        (local_skill / "SKILL.md").write_text("local\n", encoding="utf-8")
        self.assertEqual(b"local\n", (folder / "local-skill/SKILL.md").read_bytes())

    def test_linked_skills_folder_install_resumes_and_keeps_the_link(self):
        folder = self.project / ".claude/skills"
        folder.parent.mkdir()
        folder.symlink_to("../.agents/skills", target_is_directory=True)
        unchanged = folder.lstat().st_mtime_ns
        for _ in range(2):
            result = self.install("--link-claude-skills-folder")
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual(unchanged, folder.lstat().st_mtime_ns)
            self.check_host(self.project, "claude")

    def test_foreign_skills_folder_link_stops_install_before_copy(self):
        outside = self.workspace / "outside"
        outside.mkdir()
        folder = self.project / ".claude/skills"
        folder.parent.mkdir()
        folder.symlink_to(outside, target_is_directory=True)
        result = self.install("both", "--link-claude-skills-folder")
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".claude/skills", result.stderr)
        self.assertEqual([], list(outside.iterdir()))
        self.assertFalse((self.project / ".agents").exists())
        self.assertFalse((self.project / ".codex").exists())

    def test_dry_run_previews_without_changing_fresh_or_existing_folders(self):
        for existing in (False, True):
            if existing:
                self.legacy_copies()
            before = tree_files(self.project)
            result = self.install("both", "--dry-run")
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn(".claude/skills -> ../.agents/skills", result.stdout)
            self.assertIn("Create .codex/agents/change-architect.toml", result.stdout)
            self.assertEqual(before, tree_files(self.project))
            self.assertFalse((self.project / ".agents").exists())
        self.assertEqual(0, self.install().returncode)
        self.assertEqual("../.agents/skills", os.readlink(self.project / ".claude/skills"))
        result = self.install("--dry-run")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("Already installed", result.stdout)

    def test_mixed_scopes_share_identical_skills_without_exposing_private_skills(self):
        for host in HOSTS:
            folder = self.project / HOSTS[host][1]
            shutil.copytree(ROOT / "skills/ship-release", folder / "ship-release")
            (folder / host).mkdir()
            (folder / host / "SKILL.md").write_bytes(b"private")
        for _ in range(2):
            result = self.install()
            self.assertEqual(0, result.returncode, result.stderr)
            for host in HOSTS:
                folder = self.project / HOSTS[host][1]
                self.assertEqual({*TEAM_SKILLS, "ship-release", host}, {p.name for p in folder.iterdir()})
            for name in (*TEAM_SKILLS, "ship-release"):
                self.assertTrue((self.project / ".claude/skills" / name).samefile(
                    self.project / ".agents/skills" / name))

    def test_ignored_custom_skills_stay_local_after_folder_migration(self):
        for host in HOSTS:
            local = self.project / HOSTS[host][1] / "local"
            local.mkdir(parents=True)
            (local / "SKILL.md").write_bytes(b"private")
        ignore = self.project / ".git/info/exclude"
        ignore.write_text("/.agents/skills/local/\n", encoding="utf-8")
        before = tree_files(self.project)
        result = self.install()
        self.assertNotEqual(0, result.returncode)
        self.assertIn("exclusions differ", result.stderr)
        self.assertEqual(before, tree_files(self.project))
        ignore.write_text("/.agents/skills/local/\n/.claude/skills/local/\n", encoding="utf-8")
        result = self.install()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("../.agents/skills", os.readlink(self.project / ".claude/skills"))
        self.assertEqual(b"private", (self.project / ".claude/skills/local/SKILL.md").read_bytes())
        subprocess.run(["git", "add", "."], cwd=self.project, check=True)
        tracked = subprocess.check_output(["git", "ls-files"], cwd=self.project)
        self.assertNotIn(b"local", tracked)

    def test_directory_only_ignore_rules_do_not_expose_local_skill_links(self):
        private = self.project / ".agents/skills/private/SKILL.md"
        private.parent.mkdir(parents=True)
        private.write_bytes(b"one host")
        for host in HOSTS:
            local = self.project / HOSTS[host][1] / "local"
            local.mkdir(parents=True)
            (local / "SKILL.md").write_bytes(b"private")
        (self.project / ".git/info/exclude").write_text(
            "/.agents/skills/local/\n/.claude/skills/local/\n", encoding="utf-8"
        )
        result = self.install()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("ignored skill", result.stdout)
        self.assertFalse((self.project / ".claude/skills/local").is_symlink())
        self.assertFalse((self.project / ".claude/skills/private").exists())
        self.assertTrue((self.project / ".claude/skills/verify-change").is_symlink())

    def test_folder_backup_blocks_retry_even_if_link_was_published(self):
        self.assertEqual(0, self.install().returncode)
        saved = self.project / ".claude/.agent-guidelines-xyz/original"
        saved.mkdir(parents=True)
        (saved / "local.md").write_bytes(b"saved work")
        before = tree_files(self.project)
        for flags in (("--dry-run",), ()):
            result = self.install(*flags)
            self.assertNotEqual(0, result.returncode)
            self.assertIn(".agent-guidelines-xyz/original", result.stderr)
            self.assertEqual(before, tree_files(self.project))

    def test_explicit_team_only_preserves_divergent_local_skills(self):
        for host in HOSTS:
            folder = self.project / HOSTS[host][1] / "local"
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(host, encoding="utf-8")
        result = self.install("--link-claude-skills")
        self.assertEqual(0, result.returncode, result.stderr)
        for host in HOSTS:
            local = self.project / HOSTS[host][1] / "local/SKILL.md"
            self.assertEqual(host, local.read_text(encoding="utf-8"))

    def test_combines_mixed_links_and_identical_custom_skills_into_one_folder(self):
        self.assertEqual(0, self.install("--link-claude-skills").returncode)
        claude = self.project / ".claude/skills"
        shared = self.project / ".agents/skills"
        for folder in (shared, claude):
            shutil.copytree(ROOT / "skills/ship-release", folder / "ship-release")
            (folder / "local/scripts").mkdir(parents=True)
            (folder / "local/SKILL.md").write_bytes(b"local")
            script = folder / "local/scripts/test.sh"
            script.write_bytes(b"echo ok")
            script.chmod(0o755)
        before = tree_files(shared)
        for flags in ((), ("--link-claude-skills-folder",), ()):
            result = self.install("both", *flags)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertEqual("../.agents/skills", os.readlink(claude))
            self.assertEqual(before, tree_files(shared))
            self.assertEqual(4, len(list(self.project.rglob("SKILL.md"))))
            self.assertTrue(os.access(claude / "local/scripts/test.sh", os.X_OK))

    def test_folder_mode_converts_existing_exact_copies_or_links(self):
        self.legacy_copies()
        for mode in ("copies", "links"):
            with self.subTest(mode=mode):
                if mode == "links":
                    (self.project / ".claude/skills").unlink()
                    self.assertEqual(0, self.install("--link-claude-skills").returncode)
                result = self.install("both", "--link-claude-skills-folder")
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertTrue((self.project / ".claude/skills").is_symlink())
                self.check_shared_skills(self.project)

    def test_folder_mode_preserves_claude_only_skills(self):
        local = self.project / ".claude/skills/private/SKILL.md"
        local.parent.mkdir(parents=True)
        local.write_bytes(b"Claude only")
        before = tree_files(self.project)
        result = self.install("--link-claude-skills-folder")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("private", result.stderr)
        self.assertEqual(before, tree_files(self.project))

    def test_migration_rejects_unmatched_contents_and_nested_redirects(self):
        for case in ("edit", "extra", "mode", "redirect"):
            with self.subTest(case=case):
                project = self.workspace / case
                subprocess.run(["git", "init", "-q", str(project)], check=True)
                for host in (".agents", ".claude"):
                    path = project / host / "skills/local"
                    path.mkdir(parents=True)
                    (path / "SKILL.md").write_bytes(b"original")
                    (path / "example").write_bytes(b"example")
                example = project / ".claude/skills/local/example"
                if case == "edit":
                    example.write_bytes(b"modified")
                elif case == "extra":
                    (example.parent / ".extra").write_bytes(b"custom")
                elif case == "mode":
                    example.chmod(0o755)
                else:
                    example.unlink()
                    example.symlink_to(project / ".agents/skills/local/example")
                before = tree_files(project)
                result = self.install(cwd=project)
                self.assertNotEqual(0, result.returncode)
                self.assertIn("local", result.stderr)
                self.assertEqual(before, tree_files(project))
                self.assertEqual(case == "redirect", example.is_symlink())

    def test_default_reuses_folder_link_but_explicit_per_skill_mode_refuses_it(self):
        self.assertEqual(0, self.install("both", "--link-claude-skills-folder").returncode)
        self.assertEqual(0, self.install().returncode)
        result = self.install("both", "--link-claude-skills")
        self.assertNotEqual(0, result.returncode)
        self.assertIn(".claude/skills", result.stderr)
        self.assertTrue((self.project / ".claude/skills").is_symlink())
        self.check_shared_skills(self.project)

    def test_linked_skills_folder_needs_both_hosts_and_one_layout(self):
        for arguments, message in (
            (("codex", "--link-claude-skills-folder"), "needs both hosts"),
            (("claude", "--link-claude-skills-folder"), "needs both hosts"),
            (("both", "--link-claude-skills", "--link-claude-skills-folder"), "not allowed with"),
        ):
            with self.subTest(arguments=arguments):
                result = self.install(*arguments)
                self.assertNotEqual(0, result.returncode)
                self.assertIn(message, result.stderr)
                self.assertEqual([".git"], [path.name for path in self.project.iterdir()])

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
