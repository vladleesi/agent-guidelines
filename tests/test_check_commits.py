"""Check commit subjects and AI credit detection, offline and in real Git repositories."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/check-commits.py"
spec = importlib.util.spec_from_file_location("check_commits", SCRIPT)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

CLAUDE = "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"


class MessageTests(unittest.TestCase):
    def test_subjects(self):
        for subject in ("feat: add login", "fix(api)!: drop v1", "docs(read me): fix link",
                        'Revert "feat: add login"', "fixup! feat: add login", "Merge branch 'main' into work",
                        "Merge pull request #3 from a/b", f"Merge {'a' * 40} into {'b' * 40}"):
            with self.subTest(subject=subject):
                self.assertEqual([], check.message_problems(subject + "\n\nBody.\n"))
        for subject in ("Add login", "feat add login", "feat:add login", "feat(): x", "Feat: x",
                        "feature: x", "feat: ", "Merge the login work", ""):
            with self.subTest(subject=subject):
                self.assertEqual(1, len(check.message_problems(subject)))

    def test_custom_subject_replaces_the_default(self):
        pattern = r"[A-Z]+-\d+ .+"
        self.assertEqual([], check.message_problems("APP-12 Add login", pattern))
        self.assertEqual(1, len(check.message_problems("feat: add login", pattern)))

    def test_ai_credit_is_found(self):
        for line in (CLAUDE, "co-authored-by: Claude <noreply@anthropic.com>", "Co-authored-by: Claude",
                     "Co-Authored-By: Claude Code <bot@example.com>", "Co-authored-by: Codex <codex@openai.com>",
                     "Co-authored-by: Copilot <198982749+Copilot@users.noreply.github.com>",
                     "Co-authored-by: Cursor <cursoragent@cursor.com>", "Assisted-by: ChatGPT",
                     "Co-authored-by: aider (gpt-6) <noreply@aider.chat>",
                     "\N{ROBOT FACE} Generated with [Claude Code](https://claude.com/claude-code)",
                     "Made with [Cursor](https://cursor.com)", "Claude-Session: https://claude.ai/code/x",
                     "https://claude.ai/code/session_1"):
            with self.subTest(line=line):
                self.assertEqual(1, len(check.message_problems(f"feat: x\n\nBody.\n\n{line}\n")))

    def test_people_and_text_about_tools_pass(self):
        for line in ("Co-Authored-By: Jane Doe <jane@example.com>", "Co-authored-by: Claude Dupont <c@example.com>",
                     "Co-authored-by: Claude <claude@example.com>", "Co-authored-by: Devin Lee <d@example.com>",
                     "Signed-off-by: Jane Doe <jane@example.com>", "Pin Claude Code profiles to exact models.",
                     "Reject Co-Authored-By: Claude trailers.", "Generated with protoc 30.1"):
            with self.subTest(line=line):
                self.assertEqual([], check.message_problems(f"feat: x\n\n{line}\n"))


class CommandTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name)
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
                    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.com",
                    "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.com"}
        self.git("init", "-q")

    def git(self, *args, ok=True):
        result = subprocess.run(["git", *args], cwd=self.repo, env=self.env, capture_output=True, text=True)
        if ok:
            self.assertEqual(0, result.returncode, result.stderr)
        return result

    def commit(self, message):
        self.git("commit", "-q", "--allow-empty", "--cleanup=verbatim", "-m", message)
        return self.git("rev-parse", "HEAD").stdout.strip()

    def run_check(self, *args, event=None):
        env = dict(self.env)
        if event is not None:
            path = self.repo / "event.json"
            path.write_text(json.dumps(event), encoding="utf-8")
            env["GITHUB_EVENT_PATH"] = str(path)
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.repo, env=env,
                              capture_output=True, text=True)

    def test_range_names_each_bad_commit(self):
        base = self.commit("old style before the check")
        self.commit("feat: good")
        bad = self.commit("Bad subject\n\n" + CLAUDE)
        result = self.run_check("--range", f"{base}..HEAD")
        self.assertEqual(1, result.returncode)
        self.assertEqual(2, result.stderr.count(bad[:12]), result.stderr)
        self.assertEqual(0, self.run_check("--range", f"{base}..HEAD~1").returncode)
        self.assertEqual(2, self.run_check("--range", "missing..HEAD").returncode)

    def test_documented_hook_blocks_the_commit(self):
        document = (ROOT / "docs/enforcement.md").read_text(encoding="utf-8")
        install = document.split("```sh\n", 1)[1].split("```", 1)[0]
        env = {**self.env, "guidelines_dir": str(ROOT)}
        def run():
            return subprocess.run(["sh", "-c", install], cwd=self.repo, env=env, capture_output=True, text=True)
        self.assertEqual(0, run().returncode)
        self.assertNotEqual(0, self.git("commit", "--allow-empty", "-m", "Add login", ok=False).returncode)
        blocked = self.git("commit", "--allow-empty", "-m", "feat: add login", "-m", CLAUDE, ok=False)
        self.assertNotEqual(0, blocked.returncode)
        self.assertIn("credit to an AI tool", blocked.stderr)
        self.git("commit", "--allow-empty", "-m", "feat: add login")
        hook = self.repo / ".git/hooks/commit-msg"
        hook.write_text("#!/bin/sh\n# mine\n", encoding="utf-8")
        self.assertNotEqual(0, run().returncode)
        self.assertIn("# mine", hook.read_text(encoding="utf-8"))

    def test_hook_ignores_comments_and_the_verbose_diff(self):
        message = self.repo / "message"
        message.write_text(f"# {CLAUDE}\nfeat: x\n\n# ------------------------ >8 ------------------------\n"
                           f"{CLAUDE}\n", encoding="utf-8")
        result = self.run_check(str(message))
        self.assertEqual(0, result.returncode, result.stderr)

    def test_github_push(self):
        before = self.commit("old style")
        after = self.commit("feat: good")
        self.assertEqual(0, self.run_check("--github", event={"before": before, "after": after}).returncode)
        bad = self.commit("Bad subject")
        result = self.run_check("--github", event={"before": after, "after": bad})
        self.assertEqual(1, result.returncode)
        self.assertIn(bad[:12], result.stderr)
        for missing in ("0" * 40, "f" * 40):
            result = self.run_check("--github", event={"before": missing, "after": after})
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("last commit only", result.stdout)
        gone = {"before": after, "after": "0" * 40, "deleted": True}
        self.assertEqual(0, self.run_check("--github", event=gone).returncode)

    def test_github_pull_request_checks_commits_and_description(self):
        base, head = self.commit("old style"), self.commit("feat: good")
        def event(title, body):
            return {"pull_request": {"title": title, "body": body, "base": {"sha": base}, "head": {"sha": head}}}
        self.assertEqual(0, self.run_check("--github", event=event("Free-form title", None)).returncode)
        result = self.run_check("--github", event=event("Title", "Text\n\nGenerated with [Claude Code](https://x)"))
        self.assertEqual(1, result.returncode)
        self.assertIn("pull request", result.stderr)

    def test_unsupported_event_fails(self):
        result = self.run_check("--github", event={"action": "started"})
        self.assertEqual(2, result.returncode)
        self.assertIn("supports push and pull_request", result.stderr)


if __name__ == "__main__":
    unittest.main()
