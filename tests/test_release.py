"""Check release selection and publication failure paths without GitHub access."""

import importlib.util
import json
from pathlib import Path
import re
import subprocess
import unittest
from unittest.mock import call, patch


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("guideline_release", ROOT / "scripts/release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)
COMMIT = "a" * 40
OLDER = "b" * 40
TAG = "v1.0.1"
NOTES = "- Keep literal $values and `code`.\n"
REPO = "owner/repo"


def release_record(tag=TAG, *, draft=False, body=NOTES):
    return {"tag_name": tag, "draft": draft, "body": body, "prerelease": False}


def tag_ref(commit=COMMIT):
    return json.dumps([{"ref": f"refs/tags/{TAG}", "object": {"type": "commit", "sha": commit}}])


class ReleaseTests(unittest.TestCase):
    def test_release_skill_routes_resolve_inside_the_standalone_package(self):
        package = ROOT / "skills/ship-release"
        entry = package / "SKILL.md"
        references = set((package / "references").glob("*.md"))
        def destinations(source):
            return {(source.parent / link).resolve(strict=True)
                    for link in re.findall(r"\]\(([^)]+\.md)\)", source.read_text())}
        self.assertEqual(references, destinations(entry))
        self.assertIn(package / "references/changelog.md", destinations(package / "references/preparation.md"))
        for reference in references:
            self.assertLessEqual(destinations(reference), references)

    def test_release_skill_requires_the_notes_rewrite_before_every_release(self):
        package = ROOT / "skills/ship-release"
        entry = " ".join((package / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("Always rewrites the version's notes before a release is dated, merged or published", entry)
        self.assertIn("This step is required for every release", entry)
        self.assertIn("Do not ship while this step is missing", entry)
        self.assertLess(entry.index("## Improve the notes before every release"), entry.index("## Follow the stage"))
        for stage in ("preparation", "publication"):
            self.assertIn("[changelog](changelog.md)", (package / f"references/{stage}.md").read_text(encoding="utf-8"))

    def test_notes_select_first_entry_and_preserve_format(self):
        text = "# Changelog\n\n## 1.0.1 — 2026-10-25\n\n- Update.\n  More detail.\n\n## 1.0.0 — 2026-10-24\n\n- Old.\n"
        self.assertEqual(("v1.0.1", "- Update.\n  More detail.\n"), release.release_notes(text))

    def test_invalid_or_empty_first_entry_cannot_fall_back_to_an_old_release(self):
        for first in ["", "## Unreleased\n- Pending.", "## 01.0.0 — 2026-10-25\n- Invalid.",
                      "## 1.0.1 — 2026-02-30\n- Invalid.", "## 1.0.1 — 2026-10-25\n"]:
            text = first + "\n## 1.0.0 — 2026-10-24\n- Old.\n" if first else "# Changelog\n"
            with self.subTest(first=first), self.assertRaises(ValueError):
                release.release_notes(text)

    @patch.object(release, "run")
    def test_published_release_on_later_page_is_unchanged(self, run):
        run.side_effect = [json.dumps([[], [release_record()]]), tag_ref()]
        self.assertIn("already published", release.publish(TAG, NOTES, REPO, COMMIT))
        self.assertEqual(2, run.call_count)

    @patch.object(release, "run")
    def test_draft_requires_review(self, run):
        run.return_value = json.dumps([[release_record(draft=True)]])
        with self.assertRaisesRegex(ValueError, "unfinished draft"):
            release.publish(TAG, NOTES, REPO, COMMIT)
        self.assertEqual(1, run.call_count)

    @patch.object(release, "run")
    def test_api_failure_does_not_attempt_publication(self, run):
        run.side_effect = subprocess.CalledProcessError(1, ["gh", "api"], stderr="API unavailable")
        with self.assertRaises(subprocess.CalledProcessError):
            release.publish(TAG, NOTES, REPO, COMMIT)
        self.assertEqual(1, run.call_count)

    @patch.object(release, "run")
    def test_conflicting_remote_tags_are_rejected_even_if_already_published(self, run):
        for existing in ([], [release_record()]):
            with self.subTest(existing=existing):
                run.reset_mock()
                run.side_effect = [json.dumps([existing]), tag_ref(OLDER)]
                with self.assertRaisesRegex(ValueError, "Remote tag"):
                    release.publish(TAG, NOTES, REPO, COMMIT)
                self.assertEqual(2, run.call_count)

    @patch.object(release, "run")
    def test_changed_published_notes_are_rejected(self, run):
        run.return_value = json.dumps([[release_record(body="- Other notes.")]])
        with self.assertRaisesRegex(ValueError, "differs from the checked changelog"):
            release.publish(TAG, NOTES, REPO, COMMIT)
        self.assertEqual(1, run.call_count)

    @patch.object(release, "run")
    def test_exact_annotated_tag_is_peeled(self, run):
        run.side_effect = [
            json.dumps([
                {"ref": f"refs/tags/{TAG}-other", "object": {"type": "commit", "sha": OLDER}},
                {"ref": f"refs/tags/{TAG}", "object": {"type": "tag", "sha": OLDER}},
            ]),
            json.dumps({"object": {"type": "commit", "sha": COMMIT}}),
        ]
        self.assertEqual(COMMIT, release.remote_tag_commit(REPO, TAG))
        run.assert_called_with("gh", "api", f"repos/{REPO}/git/tags/{OLDER}")

    @patch.object(release, "run")
    def test_new_release_targets_checked_commit_with_exact_notes(self, run):
        for existing_tag in (False, True):
            with self.subTest(existing_tag=existing_tag):
                run.reset_mock()
                tag_setup = [tag_ref()] if existing_tag else ["[]", ""]
                run.side_effect = ["[[]]", *tag_setup, tag_ref(), "https://example.com/release\n",
                                   json.dumps(release_record()), tag_ref()]
                message = release.publish(TAG, NOTES, REPO, COMMIT)
                self.assertEqual("https://example.com/release", message)
                create_ref = call("gh", "api", "--method", "POST", f"repos/{REPO}/git/refs",
                                  "-f", f"ref=refs/tags/{TAG}", "-f", f"sha={COMMIT}")
                self.assertEqual(not existing_tag, create_ref in run.call_args_list)
                self.assertIn(call("gh", "release", "create", TAG, "--repo", REPO, "--verify-tag",
                                   "--title", TAG, "--notes-file", "-", input_text=NOTES), run.call_args_list)

    @patch.object(release, "run")
    def test_newer_release_stays_latest_and_post_publish_tag_must_match(self, run):
        run.side_effect = [json.dumps([[release_record("v1.1.0")]]), tag_ref(), tag_ref(),
                           "https://example.com/release", json.dumps(release_record()), tag_ref(OLDER)]
        with self.assertRaisesRegex(ValueError, "does not match checked commit"):
            release.publish(TAG, NOTES, REPO, COMMIT)
        self.assertIn("--latest=false", run.call_args_list[3].args)

    @patch.object(release, "run")
    def test_remote_movement_after_ref_creation_stops_publication(self, run):
        run.side_effect = ["[[]]", "[]", "", tag_ref(OLDER)]
        with self.assertRaisesRegex(ValueError, "does not match checked commit"):
            release.publish(TAG, NOTES, REPO, COMMIT)
        self.assertEqual(4, run.call_count)

    @patch.object(release, "run")
    def test_push_plans_release_only_for_a_new_version(self, run):
        previous = "## 1.0.0 — 2026-10-24\n\n- Old.\n"
        current = f"## 1.0.1 — 2026-10-25\n\n{NOTES}\n{previous}"
        for changelog, expected in [(current, (TAG, NOTES)), (previous, None)]:
            run.side_effect = [COMMIT, changelog, "100644 blob SHA\tCHANGELOG.md", previous]
            self.assertEqual(expected, release.planned_release(OLDER, COMMIT))
        run.side_effect = [COMMIT, previous.replace("- Old.", "- Changed."),
                           "100644 blob SHA\tCHANGELOG.md", previous]
        with self.assertRaisesRegex(ValueError, "choose a higher version"):
            release.planned_release(OLDER, COMMIT)
        run.side_effect = [OLDER]
        with self.assertRaisesRegex(ValueError, "Checkout does not match"):
            release.planned_release(OLDER, COMMIT)


if __name__ == "__main__":
    unittest.main()
