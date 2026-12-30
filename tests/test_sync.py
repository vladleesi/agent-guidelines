"""Exercise preservation, failure safety, and real Git release composition offline."""

import importlib.util
import io
import json
from collections import Counter
from contextlib import redirect_stderr
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
OPERATIONAL_MODULES = ("git", "ci", "release", "deployment")
spec = importlib.util.spec_from_file_location("guideline_sync", ROOT / "scripts/sync.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def one_time_files(contents, commit, ref="v1.2.0"):
    """Exercise the documented manual placement recipe; not an installer API."""
    files = {}
    core = []
    for name, content in contents.items():
        title = content.splitlines()[0]
        sections = dict(re.findall(r"^## (Core|Task guidance)\n\n(.*?)(?=^## |\Z)",
                                   content, flags=re.M | re.S))
        if not sections:
            core.append(content.rstrip())
        if "Core" in sections:
            core.append(title + "\n\n" + sections["Core"].rstrip())
        if "Task guidance" in sections:
            files[f"docs/agent-guidance/{name}.md"] = (
                title + "\n\n" + sections["Task guidance"].rstrip() + "\n").encode()
    recipe = (ROOT / "docs/design.md").read_text(encoding="utf-8")
    router = recipe.split("```markdown\n", 1)[1].split("\n```", 1)[0]
    rows = []
    for line in router.splitlines():
        path = re.search(r"`(docs/agent-guidance/[^`]+\.md)`", line)
        if path is None or path[1] in files:
            rows.append(line)
    header = (
        "# Shared coding guidelines\n\n"
        f"Source: vladleesi/agent-guidelines {ref} ({commit}).\n"
        f"Modules: {', '.join(contents)}.\n"
        "MIT notice: `docs/agent-guidance/LICENSE`.\n"
        "One-time import. Updates require explicit approval.\n"
        "Apply within this directory and descendants; preserve narrower rule scopes.\n"
        "Project-specific instructions and recorded decisions override shared defaults."
    )
    parts = [header]
    if files:
        parts.append("\n".join(rows))
    parts.extend(core)
    files["AGENTS.md"] = ("\n\n".join(parts) + "\n").encode()
    files["docs/agent-guidance/LICENSE"] = (ROOT / "LICENSE").read_bytes()
    return files


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.source = self.base / "source"
        self.target = self.base / "consumer with spaces"
        self.source.mkdir()
        self.target.mkdir()
        shutil.copytree(ROOT / "modules", self.source / "modules")
        (self.source / "docs").mkdir()
        shutil.copyfile(ROOT / "docs/design.md", self.source / "docs/design.md")
        shutil.copytree(ROOT / "scripts", self.source / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        (self.source / "AGENTS.md").write_text("PRIVATE_MAINTENANCE_SENTINEL\n", encoding="utf-8")
        self.git("init", "--quiet")
        self.git("add", ".")
        self.commit("Initial fixture")
        self.git("tag", "v1.0.0")
        self.git("tag", "v4.5.0")
        source_patch = patch.object(sync, "SOURCE", self.source)
        source_patch.start()
        self.addCleanup(source_patch.stop)
        self.stderr = io.StringIO()
        capture = redirect_stderr(self.stderr)
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.source), *args], stderr=subprocess.PIPE).decode().strip()

    def commit(self, message):
        return self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", message)

    def run_sync(self, **kwargs):
        return sync.sync(self.target, **kwargs)

    def initial(self, modules=None):
        self.run_sync(ref="v1.0.0", modules=modules or ["general", "testing"])

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.target.iterdir() if p.is_file()}

    def routed(self, *names, **options):
        return self.run_sync(ref="v4.5.0", modules=["agent-workflow", *names], layout="routed", **options)

    def test_routed_sync_matches_manual_core_and_tasks_from_the_pin(self):
        names = sorted(p.stem for p in (self.source / "modules").glob("*.md"))
        contents = {name: (self.source / f"modules/{name}.md").read_text() for name in names}
        manual = one_time_files(contents, self.git("rev-parse", "HEAD"), "v4.5.0")
        (self.source / "docs/design.md").write_text("uncommitted instructions")
        (self.source / "modules/git.md").write_text("uncommitted instructions")
        with self.assertRaisesRegex(ValueError, "Out of sync"):
            self.routed(*names[1:], check=True)
        self.assertEqual([], list(self.target.iterdir()))
        self.routed(*names[1:])
        root = (self.target / "AGENTS.md").read_bytes()
        for name, content in contents.items():
            title, body = content.split("\n\n## Core\n\n")
            core = title + "\n\n" + body.split("## Task guidance")[0].strip()
            self.assertEqual(1, root.count(core.encode()))
        self.assertIn(manual["AGENTS.md"].split(b"## Local task guidance")[1].split(b"# Agent workflow")[0].strip(), root)
        for key, body in manual.items():
            if key.startswith("docs/") and key.endswith(".md"):
                self.assertEqual(sync.START + b"\n" + body + sync.END + b"\n", (self.target / key).read_bytes())
                self.assertNotIn(body.split(b"\n\n", 1)[1].strip(), root)
        self.assertFalse((self.target / sync.TASK_DIR / "deployment.md").exists())
        self.run_sync(check=True)
        self.assertIn("already up to date", self.run_sync())
        self.assertLess(len(root), len(sync.compose("v4.5.0", self.git("rev-parse", "HEAD"), names)))

    def test_routed_selection_drift_and_return_to_inline_preserve_local_bytes(self):
        root = self.target / "AGENTS.md"
        root.write_bytes(b"Project\r\n\r\n")
        self.routed("python", "git")
        tasks = self.target / sync.TASK_DIR
        python = tasks / "python.md"
        prefix, suffix = b"Local\r\n", b"\r\nAfter\r\n"
        python.write_bytes(prefix + python.read_bytes().rstrip() + suffix)
        self.run_sync(check=True)
        original = python.read_bytes()
        python.write_bytes(original.replace(b"# Python", b"# Changed"))
        with self.assertRaisesRegex(ValueError, "python.md"):
            self.run_sync(check=True)
        self.assertIn(b"# Changed", python.read_bytes())
        self.run_sync(modules=["agent-workflow", "python"])
        self.assertEqual(original, python.read_bytes())
        self.assertFalse((tasks / "git.md").exists())
        self.assertNotIn(b"git.md", root.read_bytes())
        self.run_sync(layout="inline")
        self.assertEqual(prefix + suffix, python.read_bytes())
        self.assertFalse((tasks / "agent-workflow.md").exists())
        self.assertTrue(root.read_bytes().startswith(b"Project\r\n\r\n"))
        self.assertIn(b"## Task guidance", root.read_bytes())
        self.assertNotIn("layout", json.loads((self.target / sync.MANIFEST).read_bytes()))
        self.run_sync(check=True)

    def test_routed_operations_reach_their_rules_from_root_and_nested_directories(self):
        self.routed("general", "ci", "git", "testing")
        root = self.target / "AGENTS.md"
        text = root.read_text()
        self.assertIn("Copy identifiers directly from tool output", text)
        scenarios = (
            ("push a fix", "Before pushing", "ci", "failed job log"),
            ("draft a PR", "pull requests", "git", "risks and rollout steps"),
            ("name a helper", "renamed files or names", "general", "test helpers"),
            *((f"write {prose}", prose, "general", "reread new or materially changed prose")
              for prose in ("docs", "UI text", "error messages", "landing pages",
                            "release notes", "commit and PR text", "posts")),
            ("check a deployment", "deployment verification", "testing", "user-facing address"),
            ("save a rollback point", "checkpoints", "agent-workflow", "rotation"),
            ("hand over finished edits", "ready for the user's review", "agent-workflow",
             "authorizes no commit, push or publication"),
        )
        nested = self.target / "src/backend"
        nested.mkdir(parents=True)
        for scenario, trigger, module, rule in scenarios:
            rows = [line for line in text.splitlines() if line.startswith("| ")
                    and re.search(rf"\b{re.escape(trigger)}\b", line.split("|")[1])]
            with self.subTest(scenario=scenario):
                self.assertEqual(1, len(rows))
                route = rows[0].split("`")[1]
                self.assertEqual(f"docs/agent-guidance/{module}.md", route)
                for start in (self.target, nested):
                    owner = next(p for p in (start, *start.parents) if (p / "AGENTS.md").is_file())
                    self.assertIn(rule, " ".join((owner / route).read_text().split()))

    def test_routed_rejects_unsafe_paths_and_unowned_or_malformed_files_before_writes(self):
        external = self.base / "outside"
        external.mkdir()
        for component in ("docs", "docs/agent-guidance", "docs/agent-guidance/git.md"):
            path = self.target / component
            path.parent.mkdir(parents=True, exist_ok=True)
            path.symlink_to(external, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "Unsafe|symlink"):
                self.routed("git")
            self.assertEqual([], list(external.iterdir()))
            path.unlink()
        for content in (b"Local", sync.START, sync.END, sync.START + b"\nowned elsewhere\n" + sync.END):
            path.write_bytes(content)
            with self.assertRaises(ValueError):
                self.routed("git")
            self.assertEqual(content, path.read_bytes())
            self.assertEqual({}, self.snapshot())
            self.assertEqual([path], list(path.parent.iterdir()))

    def test_routed_rejects_invalid_pin_routes_and_sections_before_writing(self):
        with self.assertRaisesRegex(ValueError, "v4.5.0"):
            self.run_sync(ref="v1.0.0", modules=["agent-workflow"], layout="routed")
        for path, change, error in [
            ("docs/design.md", lambda s: s.replace("/git.md", "/unrelated.md"), "Missing task routes"),
            ("docs/design.md", lambda s: s.replace("/ci.md", "/git.md"), "Duplicate task route"),
            ("modules/git.md", lambda s: s.replace("## Core", "## Typo"), "Invalid Core"),
            ("modules/git.md", lambda s: s.replace("## Task guidance", "## Other"), "Invalid Task"),
        ]:
            original = sync.git
            def altered(*args):
                data = original(*args)
                if args[0] == "show" and args[-1].endswith(":" + path):
                    return change(data.decode()).encode()
                return data
            with patch.object(sync, "git", side_effect=altered), self.assertRaisesRegex(ValueError, error):
                self.routed("git")
            self.assertEqual([], list(self.target.iterdir()))
        self.routed("git")
        manifest = self.target / sync.MANIFEST
        pin = json.loads(manifest.read_bytes())
        for invalid in ({"layout": "invalid"}, {"tasks": ["../outside"]}, {"tasks": ["git", "git"]}):
            manifest.write_bytes(sync.encoded_json({**pin, **invalid}))
            with self.assertRaisesRegex(ValueError, "Invalid routed pin"):
                self.run_sync(layout="inline")

    def test_routed_recovery_checks_new_files_and_retirements(self):
        self.initial(["agent-workflow", "git"])
        write = sync.atomic_write
        def interrupt(path, content, expected):
            if path.name == "AGENTS.md":
                raise OSError("interrupted")
            write(path, content, expected)
        with patch.object(sync, "atomic_write", side_effect=interrupt), self.assertRaises(OSError):
            self.routed("git")
        task = self.target / sync.TASK_DIR / "git.md"
        initial = task.read_bytes()
        task.write_bytes(initial + b"Local change\n")
        with self.assertRaisesRegex(ValueError, "differs from the pending"):
            self.run_sync(recover=True)
        task.write_bytes(initial)
        self.run_sync(recover=True)
        self.run_sync(check=True)
        self.interrupt_before_manifest(["agent-workflow", "python"])
        self.assertFalse(task.exists())
        self.run_sync(recover=True)
        self.run_sync(check=True)

    def test_routed_recovery_after_manifest_write_validates_retired_paths(self):
        self.routed("git")
        write = sync.atomic_write
        def interrupt(path, content, expected):
            write(path, content, expected)
            if path.name == sync.MANIFEST:
                raise OSError("interrupted")
        with patch.object(sync, "atomic_write", side_effect=interrupt), self.assertRaises(OSError):
            self.run_sync(layout="inline")
        task = self.target / sync.TASK_DIR / "git.md"
        task.write_bytes(b"New local content")
        with self.assertRaisesRegex(ValueError, "differs from the pending"):
            self.run_sync(recover=True)
        task.unlink()
        self.run_sync(recover=True)
        self.run_sync(check=True)

    def test_routed_cli_and_byte_limit_cover_local_multibyte_text_without_writes(self):
        root = self.target / "AGENTS.md"
        text = "Café\r\n".encode()
        root.write_bytes(text)
        with self.assertRaisesRegex(ValueError, "exceeds --max-bytes"):
            self.run_sync(measure=True, max_bytes=len(text)-1)
        command = [sys.executable, str(self.source / "scripts/sync.py"), "--target", str(self.target)]
        initial = command + ["--ref", "v4.5.0", "--modules", "agent-workflow", "ci", "--layout", "routed"]
        result = subprocess.run(initial + ["--max-bytes", "20"], capture_output=True)
        self.assertIn(b"exceeds --max-bytes", result.stderr)
        self.assertEqual([root], list(self.target.iterdir()))
        self.assertEqual(text, root.read_bytes())
        subprocess.run(initial, capture_output=True, check=True)
        size = len(root.read_bytes())
        result = subprocess.run(command + ["--check", "--max-bytes", str(size)], capture_output=True, check=True)
        self.assertIn(f"{size} bytes".encode(), result.stdout)
        self.assertTrue((self.target / sync.TASK_DIR / "ci.md").is_file())

    def test_selection_pin_and_idempotence(self):
        self.initial()
        before = self.snapshot()
        body = before["AGENTS.md"].decode()
        self.assertIn("# General engineering", body)
        self.assertIn("# Testing and validation", body)
        self.assertNotIn("# Compose UI", body)
        self.assertNotIn("PRIVATE_MAINTENANCE_SENTINEL", body)
        manifest = json.loads(before[sync.MANIFEST])
        self.assertEqual(manifest, {"ref": "v1.0.0", "commit": self.git("rev-parse", "HEAD"),
                                    "modules": ["general", "testing"]})
        self.run_sync()
        self.run_sync(check=True)
        self.assertEqual(before, self.snapshot())

    def test_existing_and_later_local_rules_preserved_byte_for_byte(self):
        local = b"# Project rules\r\n\r\nUse local conventions.\r\n"
        agents = self.target / "AGENTS.md"
        agents.write_bytes(local)
        self.initial()
        first = agents.read_bytes()
        self.assertTrue(first.startswith(local))
        suffix = b"\r\n# More local rules\r\nKeep this too.\r\n"
        agents.write_bytes(first + suffix)
        self.run_sync(modules=["frontend"])
        updated = agents.read_bytes()
        self.assertTrue(updated.startswith(local))
        self.assertTrue(updated.endswith(suffix))
        self.assertNotIn(b"# General engineering", updated)
        self.run_sync(check=True)

    def test_pinned_git_reads_disable_local_object_replacement(self):
        with patch.object(subprocess, "run", wraps=subprocess.run) as run:
            self.initial()
        commands = [call.args[0] for call in run.call_args_list]
        self.assertTrue(commands)
        for command in commands:
            self.assertIn("--no-replace-objects", command)

    def test_dirty_source_cannot_change_pinned_output(self):
        self.initial()
        before = self.snapshot()
        (self.source / "modules/general.md").write_text("# Changed\n", encoding="utf-8")
        self.run_sync()
        self.assertEqual(before, self.snapshot())

    def test_upgrade_reuses_selection_and_preserves_local_rules(self):
        self.initial()
        agents = self.target / "AGENTS.md"
        agents.write_bytes(b"# Local\n\n" + agents.read_bytes())
        module = self.source / "modules/general.md"
        module.write_bytes(module.read_bytes() + b"\n- A new fixture rule.\n")
        self.git("add", "modules/general.md")
        self.commit("Update fixture")
        self.git("tag", "v1.1.0")
        self.run_sync(ref="v1.1.0")
        self.assertTrue(agents.read_bytes().startswith(b"# Local\n\n"))
        self.assertIn(b"A new fixture rule", agents.read_bytes())
        manifest = json.loads((self.target / sync.MANIFEST).read_bytes())
        self.assertEqual(manifest["modules"], ["general", "testing"])
        self.assertEqual(manifest["ref"], "v1.1.0")

    def test_check_detects_drift_without_writing(self):
        self.initial()
        agents = self.target / "AGENTS.md"
        agents.write_bytes(agents.read_bytes().replace(b"# General engineering", b"# Edited content"))
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "Out of sync"):
            self.run_sync(check=True)
        self.assertEqual(before, self.snapshot())

    def test_check_on_uninitialized_target_does_not_write(self):
        with self.assertRaisesRegex(ValueError, "Out of sync"):
            self.run_sync(ref="v1.0.0", modules=["general"], check=True)
        self.assertEqual({}, self.snapshot())

    def test_invalid_selection_and_ref_fail_before_writes(self):
        self.initial()
        before = self.snapshot()
        cases = [
            {"modules": ["general", "missing"]}, {"modules": ["../AGENTS"]},
            {"modules": ["general", "general"]}, {"modules": []},
            {"ref": "main"}, {"ref": "v01.0.0"}, {"ref": "v9.9.9"},
        ]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.run_sync(**case)
            self.assertEqual(before, self.snapshot())

    def test_malformed_markers_are_not_overwritten(self):
        agents = self.target / "AGENTS.md"
        cases = [sync.START, sync.END, sync.END + b"\n" + sync.START,
                 sync.START + b"\n" + sync.START + b"\n" + sync.END,
                 b"text " + sync.START + b"\n" + sync.END,
                 sync.START + b" extra\n" + sync.END,
                 sync.START + b"\r extra\n" + sync.END,
                 sync.START + b"\ntext" + sync.END,
                 sync.START + b"\n" + sync.END + b" extra",
                 sync.START + b"\n" + sync.END + b"\r extra"]
        for content in cases:
            agents.write_bytes(content)
            before = self.snapshot()
            with self.subTest(content=content), self.assertRaises(ValueError):
                self.run_sync(ref="v1.0.0", modules=["general"])
            self.assertEqual(before, self.snapshot())

    def test_crlf_markers_preserve_surrounding_bytes(self):
        agents = self.target / "AGENTS.md"
        prefix, suffix = b"# Local\r\n\r\n", b"\r\n# Local suffix\r\n"
        agents.write_bytes(prefix + sync.START + b"\r\nold\r\n" + sync.END + suffix)
        self.initial()
        self.assertTrue(agents.read_bytes().startswith(prefix))
        self.assertTrue(agents.read_bytes().endswith(suffix))
        self.run_sync(check=True)

    def test_moved_tag_is_rejected(self):
        self.initial()
        before = self.snapshot()
        (self.source / "new.txt").write_text("new commit", encoding="utf-8")
        self.git("add", "new.txt")
        self.commit("Next fixture")
        self.git("tag", "--force", "v1.0.0")
        with self.assertRaisesRegex(ValueError, "tag moved"):
            self.run_sync()
        self.assertEqual(before, self.snapshot())

    def test_invalid_manifest_is_not_overwritten(self):
        manifest = self.target / sync.MANIFEST
        invalid_modules = json.dumps(
            {"ref": "v1.0.0", "commit": self.git("rev-parse", "HEAD"), "modules": None}
        ).encode()
        for content in [b"", b"{}", b"not json", b"[]", b'{"ref":"v1.0.0"}', invalid_modules,
                        b'{"ref":"v1.0.0","commit":"bad","modules":["general"]}']:
            manifest.write_bytes(content)
            with self.subTest(content=content), self.assertRaises(ValueError):
                self.run_sync(ref="v1.0.0", modules=["general"])
            self.assertEqual(content, manifest.read_bytes())
            self.assertFalse((self.target / "AGENTS.md").exists())

    def test_symlink_outputs_rejected_without_changing_referent(self):
        external = self.base / "external.md"
        external.write_bytes(b"Do not overwrite\n")
        for name in ["AGENTS.md", sync.MANIFEST, sync.PENDING]:
            link = self.target / name
            link.symlink_to(external)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "symlink"):
                self.run_sync(ref="v1.0.0", modules=["general"])
            self.assertEqual(b"Do not overwrite\n", external.read_bytes())
            link.unlink()
        self.assertEqual({}, self.snapshot())

    def test_local_change_during_sync_is_preserved(self):
        self.initial()
        agents = self.target / "AGENTS.md"
        manifest = (self.target / sync.MANIFEST).read_bytes()
        edited = agents.read_bytes() + b"\nNew local instructions.\n"
        atomic_write = sync.atomic_write

        def edit_before_write(path, content, expected):
            agents.write_bytes(edited)
            atomic_write(path, content, expected)

        with patch.object(sync, "atomic_write", side_effect=edit_before_write):
            with self.assertRaisesRegex(ValueError, "changed during synchronization"):
                self.run_sync(modules=["python"])
        self.assertEqual(edited, agents.read_bytes())
        self.assertEqual(manifest, (self.target / sync.MANIFEST).read_bytes())
        self.assertFalse((self.target / sync.PENDING).exists())

    def interrupt_before_manifest(self, modules=None):
        atomic_write = sync.atomic_write

        def fail_second_write(path, content, expected):
            if path.name == sync.MANIFEST:
                raise OSError("simulated interrupted batch")
            atomic_write(path, content, expected)

        with patch.object(sync, "atomic_write", side_effect=fail_second_write):
            with self.assertRaisesRegex(OSError, "interrupted batch"):
                self.run_sync(modules=modules or ["python"])

    def test_interrupted_pair_requires_explicit_recovery_even_at_same_tag(self):
        self.initial()
        self.interrupt_before_manifest()
        interrupted = self.snapshot()
        self.assertIn(b"# Python", interrupted["AGENTS.md"])
        self.assertEqual(["general", "testing"], json.loads(interrupted[sync.MANIFEST])["modules"])
        for check in (False, True):
            with self.assertRaisesRegex(ValueError, "Pending synchronization"):
                self.run_sync(check=check)
            self.assertEqual(interrupted, self.snapshot())
        subprocess.run(
            [sys.executable, str(self.source / "scripts/sync.py"), "--target", str(self.target), "--recover"],
            capture_output=True, check=True,
        )
        self.run_sync(check=True)
        self.assertEqual(["python"], json.loads(self.snapshot()[sync.MANIFEST])["modules"])
        self.assertNotIn(sync.PENDING, self.snapshot())

    def test_recovery_will_not_overwrite_an_edit_after_interruption(self):
        self.initial()
        self.interrupt_before_manifest()
        agents = self.target / "AGENTS.md"
        agents.write_bytes(agents.read_bytes() + b"\nLocal change after interruption.\n")
        interrupted = self.snapshot()
        with self.assertRaisesRegex(ValueError, "differs from the pending"):
            self.run_sync(recover=True)
        self.assertEqual(interrupted, self.snapshot())

    def test_pending_record_excludes_another_synchronizer(self):
        self.initial()
        atomic_write = sync.atomic_write

        def competing_write(path, content, expected):
            with self.assertRaisesRegex(ValueError, "Pending synchronization"):
                self.run_sync(modules=["backend"])
            atomic_write(path, content, expected)

        with patch.object(sync, "atomic_write", side_effect=competing_write):
            self.run_sync(modules=["python"])
        self.run_sync(check=True)

    def test_removed_module_fails_with_migration_hint_before_writes(self):
        self.initial()
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "'delivery'.*select git ci release deployment"):
            self.run_sync(modules=["agent-workflow", "delivery"])
        self.assertEqual(before, self.snapshot())
        manifest = self.target / sync.MANIFEST
        saved = json.loads(manifest.read_bytes())
        manifest.write_bytes(sync.encoded_json({**saved, "modules": ["delivery", "testing"]}))
        edited = self.snapshot()
        for check in (False, True):
            with self.subTest(check=check), self.assertRaisesRegex(ValueError, "git ci release deployment"):
                self.run_sync(check=check)
            self.assertEqual(edited, self.snapshot())

    def test_selection_without_leading_baseline_warns_and_still_composes(self):
        self.initial(["general", "agent-workflow"])
        self.assertIn("select agent-workflow first", self.stderr.getvalue())
        self.stderr.seek(0)
        self.stderr.truncate()
        self.run_sync(modules=["agent-workflow", "general"])
        self.run_sync(check=True)
        self.assertEqual("", self.stderr.getvalue())
        self.assertEqual(["agent-workflow", "general"],
                         json.loads(self.snapshot()[sync.MANIFEST])["modules"])

    def test_v3_requires_baseline_even_when_upgrading_a_saved_selection(self):
        self.initial(["general"])
        self.git("tag", "v3.0.0")
        before = self.snapshot()
        for selection in (None, ["general", "agent-workflow"]):
            with self.assertRaisesRegex(ValueError, "select agent-workflow first"):
                self.run_sync(ref="v3.0.0", modules=selection)
            self.assertEqual(before, self.snapshot())
        self.run_sync(ref="v3.0.0", modules=["agent-workflow", "general"])
        self.run_sync(check=True)

    def test_v3_can_correct_a_specialist_only_pin_written_by_an_older_sync(self):
        self.initial(["general"])
        self.git("tag", "v3.0.0")
        manifest = self.target / sync.MANIFEST
        pin = json.loads(manifest.read_bytes())
        manifest.write_bytes(sync.encoded_json({**pin, "ref": "v3.0.0"}))
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "select agent-workflow first"):
            self.run_sync(check=True)
        self.assertEqual(before, self.snapshot())
        self.run_sync(modules=["agent-workflow", "general"])
        self.run_sync(check=True)

    def test_nested_scope_does_not_touch_parent(self):
        (self.target / "AGENTS.md").write_bytes(b"Parent rules\n")
        nested = self.target / "src"
        nested.mkdir()
        sync.sync(nested, ref="v1.0.0", modules=["kotlin"])
        self.assertEqual(b"Parent rules\n", (self.target / "AGENTS.md").read_bytes())
        self.assertIn(b"# Kotlin", (nested / "AGENTS.md").read_bytes())

    def test_readme_cli_works_from_a_shallow_release_clone(self):
        clone = self.base / "release clone"
        subprocess.run(["git", "clone", "--quiet", "--branch", "v1.0.0", "--depth", "1",
                        self.source.as_uri(), str(clone)], capture_output=True, check=True)
        command = [sys.executable, str(clone / "scripts/sync.py"), "--target", str(self.target)]
        subprocess.run(command + ["--ref", "v1.0.0", "--modules", "agent-workflow", "general",
                                  "frontend", "testing", "security", "git", "ci", "deployment"],
                       capture_output=True, check=True)
        before = self.snapshot()
        subprocess.run(command + ["--check"], capture_output=True, check=True)
        self.assertEqual(before, self.snapshot())
        failed = subprocess.run(command + ["--ref", "main"], capture_output=True)
        self.assertEqual(1, failed.returncode)
        self.assertIn(b"error:", failed.stderr)

    def test_each_module_is_independently_composable(self):
        for module in sorted((ROOT / "modules").glob("*.md")):
            self.run_sync(ref="v1.0.0", modules=[module.stem])
            body = (self.target / "AGENTS.md").read_bytes()
            self.assertIn(module.read_bytes().strip(), body)
            self.assertEqual(1, body.count(sync.START))
            headings = [line for line in body.splitlines() if line.startswith(b"# ")]
            self.assertEqual([b"# Shared coding guidelines", module.read_bytes().splitlines()[0]],
                             headings)
            self.run_sync(check=True)

    def test_one_time_placement_preserves_every_pinned_rule_and_routes_all_task_files(self):
        names = sorted(p.stem for p in (self.source / "modules").glob("*.md"))
        selections = [names, *([name] for name in names),
                      ["agent-workflow", "general", "product", "kotlin", "compose", "testing",
                       "security", "git", "ci", "release"],
                      ["agent-workflow", "general", "python", "backend", "testing",
                       "security", "git", "ci", "release", "deployment"]]
        for selection in selections:
            with self.subTest(selection=selection):
                self.run_sync(ref="v1.0.0", modules=selection)
                self.run_sync(check=True)
                commit = json.loads((self.target / sync.MANIFEST).read_bytes())["commit"]
                # Fixture v1.0.0 carries the pending source. Read pinned blobs,
                # just as the staged import does, rather than working-tree copies.
                contents = {name: sync.git("show", f"{commit}:modules/{name}.md").decode()
                            for name in selection}
                files = one_time_files(contents, commit, ref="v1.0.0")
                root = files["AGENTS.md"].decode()
                routes = {
                    "general": "any prose for people",
                    "agent-workflow": "change reviews",
                    "testing": "service fakes",
                    "git": "Preparing commits",
                    "security": "third-party code",
                    "product": "redesigns",
                }
                for name, trigger in routes.items():
                    if name in selection:
                        route = next(line for line in root.splitlines()
                                     if f"`docs/agent-guidance/{name}.md`" in line)
                        self.assertIn(trigger, route)
                        if name == "agent-workflow":
                            self.assertIn("agent-guidelines update checks", route)
                            self.assertIn("difficode is installed", route)
                            self.assertIn("without Renovate or Dependabot alerts", route)
                imported = "\n".join(value.decode() for path, value in files.items()
                                     if path.endswith(".md"))
                def bullets(text):
                    return Counter(b.rstrip() for b in re.findall(
                        r"^- .*?(?=\n- |\n#+ |\Z)", text, flags=re.M | re.S))
                expected = Counter()
                for content in contents.values():
                    expected.update(bullets(content))
                self.assertEqual(expected, bullets(imported))
                paths = re.findall(r"`(docs/agent-guidance/[^`]+\.md)`", root)
                self.assertCountEqual(paths, [p for p in files if p.endswith(".md")
                                             and p != "AGENTS.md"])
                self.assertEqual(len(paths), len(set(paths)))
                self.assertNotIn("@docs/", root)
                self.assertNotIn(sync.START.decode(), imported)
                self.assertNotIn(sync.END.decode(), imported)
                self.assertNotIn(sync.MANIFEST, files)
                self.assertNotIn("Generated section:", imported)
                self.assertEqual((ROOT / "LICENSE").read_bytes(),
                                 files["docs/agent-guidance/LICENSE"])
                # Materialize the import and resolve from its owning file, even
                # when a task begins in a different working directory.
                with tempfile.TemporaryDirectory(dir=self.base) as temporary:
                    project = Path(temporary)
                    for path, value in files.items():
                        output = project / path
                        output.parent.mkdir(parents=True, exist_ok=True)
                        output.write_bytes(value)
                    nested = project / "src/backend"
                    nested.mkdir(parents=True)
                    for path in paths:
                        self.assertEqual(files[path], (nested.parents[1] / path).read_bytes())

    def test_critical_rules_stay_in_core(self):
        content = (ROOT / "modules/deployment.md").read_text(encoding="utf-8")
        self.assertNotIn("## Task guidance", content)
        phrases = {
            "agent-workflow": ["instruction hierarchy", "they grant no authority",
                               "Copy identifiers directly", "before offering or applying updates",
                               "your own permissions", "staged, unstaged, and untracked",
                               "git reset --hard", "force pushes", "smallest change",
                               "Confirm authorization", "freeze", "within approved boundaries",
                               "Never make a check pass by weakening it",
                               "Claim a check passed only if you ran it",
                               "while a required check is unresolved",
                               "only the top-level agent", "Honor opt-outs until re-enabled",
                               "explicit user approval for the proposed release"],
            "backend": ["unknown-field", "Verify mixed-version", "recovery before destructive changes",
                        "Never edit or delete a migration", "Keep private responses out by default"],
            "ci": ["untrusted contribution checks", "full commit SHAs in every job",
                   "before pushing for required local checks"],
            "compose": ["supported runtime test matrix", "physical-device before/after"],
            "deployment": ["stop that change", "stop criteria", "show the plan or diff"],
            "frontend": ["public indexable pages", "validate output and links"],
            "general": ["recorded decisions", "supported contracts", "mixed-version behavior",
                        "successful-looking defaults", "copyright and license notices", "add no unsupported claims"],
            "git": ["within user authorization", "all staged content", "attribution policy",
                    "Never credit an AI tool or agent", "read the last 20 subjects",
                    "override the authorized identity without explicit user approval"],
            "kotlin": ["every affected target and source set", "compile affected source sets"],
            "python": ["Validate external values at runtime", "untrusted inputs out of shell evaluation"],
            "product": ["outside the current milestone", "proceed unless the user redirects"],
            "release": ["release process expects", "published identifier resolves",
                        "granted authorization"],
            "security": ["resource-level authorization", "Never commit credentials",
                         "one exception per finding", "scanner-enforced expiry",
                         "locations without values", "revoking or rotating",
                         "History cleanup requires separate explicit authorization",
                         "official registry", "never suppress findings to pass CI"],
            "testing": ["authorization failures", "Validate distributables", "suitable runtime",
                        "fault checks, clean builds and CI equivalents",
                        "missing runtime leaves unverified"],
        }
        self.assertCountEqual(phrases, [p.stem for p in (ROOT / "modules").glob("*.md")])
        for name, required in phrases.items():
            content = (ROOT / "modules" / f"{name}.md").read_text(encoding="utf-8")
            core = content.split("## Core\n", 1)[1].split("## Task guidance", 1)[0]
            for phrase in required:
                with self.subTest(module=name, safeguard=phrase):
                    self.assertIn(phrase, " ".join(core.split()))

    def test_size_is_reported_and_max_lines_is_opt_in(self):
        agents = self.target / "AGENTS.md"
        agents.write_bytes(b"# Local\n\nRule.\n")
        message = self.run_sync(ref="v1.0.0", modules=["general"])
        total = len(agents.read_bytes().splitlines())
        self.assertIn(f"AGENTS.md: {total} lines (shared block {total - 4}, local 4)", message)
        self.assertIn(f"AGENTS.md: {total} lines", self.run_sync(check=True))
        self.assertIn(f"AGENTS.md: {total} lines", self.run_sync(check=True, max_lines=total))
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, f"{total} lines.*exceeds --max-lines {total - 1}"):
            self.run_sync(check=True, max_lines=total - 1)
        with self.assertRaisesRegex(ValueError, "exceeds --max-lines"):
            self.run_sync(modules=["general", "testing"], max_lines=total)
        self.assertEqual(before, self.snapshot())
        for invalid in (0, -1, True, "10"):
            with self.subTest(max_lines=invalid), self.assertRaisesRegex(ValueError, "positive integer"):
                self.run_sync(check=True, max_lines=invalid)
        self.assertEqual(before, self.snapshot())

    def test_default_check_ignores_size(self):
        agents = self.target / "AGENTS.md"
        agents.write_bytes(b"".join(b"- Local rule %d.\n" % i for i in range(2000)))
        self.initial()
        self.assertIn("Instructions match the pinned release", self.run_sync(check=True))
        result = subprocess.run([sys.executable, str(self.source / "scripts/sync.py"),
                                 "--target", str(self.target), "--check"], capture_output=True)
        self.assertEqual(0, result.returncode)

    def test_measure_reads_one_time_imports_without_writing(self):
        agents = self.target / "AGENTS.md"
        with self.assertRaisesRegex(ValueError, "Nothing to measure"):
            self.run_sync(measure=True)
        agents.write_bytes(b"# Project\r\n\r\n- Rule.\r\n")
        (self.target / sync.PENDING).write_bytes(b"left alone")
        before = self.snapshot()
        self.assertEqual("AGENTS.md: 3 lines (no shared block)", self.run_sync(measure=True))
        self.assertEqual("AGENTS.md: 3 lines (no shared block)",
                         self.run_sync(measure=True, max_lines=3))
        with self.assertRaisesRegex(ValueError, "exceeds --max-lines 2"):
            self.run_sync(measure=True, max_lines=2)
        for options in ({"ref": "v1.0.0"}, {"modules": ["git"]}, {"check": True}):
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, "--measure accepts"):
                self.run_sync(measure=True, **options)
        agents.write_bytes(b"text " + sync.START + b"\n" + sync.END + b"\n")
        with self.assertRaisesRegex(ValueError, "own lines"):
            self.run_sync(measure=True)
        agents.write_bytes(before["AGENTS.md"])
        self.assertEqual(before, self.snapshot())
        command = [sys.executable, str(self.source / "scripts/sync.py"), "--target", str(self.target),
                   "--measure"]
        for value in ("0", "-3", "abc", "１"):
            with self.subTest(value=value):
                self.assertEqual(2, subprocess.run(command + ["--max-lines", value],
                                                   capture_output=True).returncode)
        failed = subprocess.run(command + ["--max-lines", "2"], capture_output=True)
        self.assertEqual(1, failed.returncode)
        self.assertIn(b"exceeds --max-lines 2", failed.stderr)

    def test_recipe_overhead_and_example_core_stay_within_budget(self):
        names = sorted(p.stem for p in (ROOT / "modules").glob("*.md"))
        contents = {name: (ROOT / "modules" / f"{name}.md").read_text(encoding="utf-8")
                    for name in names}
        root = one_time_files(contents, "0" * 40)["AGENTS.md"].decode()
        first_core = root.index("\n\n" + contents[names[0]].splitlines()[0] + "\n")
        # Header and routing count toward the 100-line project budget.
        self.assertLessEqual(len(root[:first_core].splitlines()), 35)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        examples = re.findall(r"^\*\*(.+?):\*\* `([a-z -]+)`$", readme, flags=re.M)
        self.assertGreaterEqual(len(examples), 2)
        for label, selection in examples:
            with self.subTest(example=label):
                self.assertEqual(sync.BASELINE, selection.split()[0])
            core = []
            for name in selection.split():
                content = contents[name]
                core.append(content.splitlines()[0] + "\n\n" + content.split(
                    "## Core\n", 1)[1].split("## Task guidance", 1)[0].strip())
            with self.subTest(example=label):
                # Revisit the instruction budget before this guard is relaxed.
                self.assertLessEqual(len("\n\n".join(core).splitlines()), 175)

    def test_core_rules_have_one_owner(self):
        """Flag near-duplicate Core bullets across modules; the baseline owns shared safeguards."""
        stop = {"the", "and", "or", "a", "an", "to", "of", "in", "for", "with", "on", "only",
                "when", "as", "by", "be", "not", "do", "it", "its", "that", "is", "are"}
        bullets = []
        for path in sorted((ROOT / "modules").glob("*.md")):
            core = path.read_text(encoding="utf-8").split("## Core\n", 1)[1].split(
                "## Task guidance", 1)[0]
            for bullet in re.findall(r"^- .*?(?=\n- |\Z)", core, flags=re.M | re.S):
                words = set(re.findall(r"[a-z]+", bullet.lower())) - stop
                bullets.append((path.stem, bullet.split("\n", 1)[0], words))
        for (first, line, words), (second, other, more) in (
                (a, b) for i, a in enumerate(bullets) for b in bullets[i + 1:]):
            if first != second:
                with self.subTest(first=line, second=other):
                    self.assertLess(len(words & more) / len(words | more), 0.35)

    def test_operational_selections_include_only_requested_modules_in_order(self):
        selections = [["git"], ["git", "ci", "release"], ["git", "ci", "deployment"],
                      list(OPERATIONAL_MODULES)]
        for selection in selections:
            with self.subTest(selection=selection):
                self.run_sync(ref="v1.0.0", modules=selection)
                body = (self.target / "AGENTS.md").read_bytes()
                contents = [(ROOT / "modules" / f"{name}.md").read_bytes() for name in selection]
                headings = [line for line in body.splitlines() if line.startswith(b"# ")]
                self.assertEqual([b"# Shared coding guidelines"] +
                                 [content.splitlines()[0] for content in contents], headings)
                for content in contents:
                    self.assertEqual(1, body.count(content.strip()))
                manifest = json.loads((self.target / sync.MANIFEST).read_bytes())
                self.assertEqual(selection, manifest["modules"])
                self.run_sync(check=True)


if __name__ == "__main__":
    unittest.main()
