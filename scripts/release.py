"""Publish a version introduced by a checked main-branch push."""

import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import subprocess


VERSION = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"
HEADER = re.compile(rf"## ({VERSION}) — ([0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}})")
TAG = re.compile("v" + VERSION)
SHA = re.compile(r"[0-9a-f]{40}")
INITIAL_PUSH = "0" * 40


def release_notes(changelog: str) -> tuple[str, str]:
    lines = changelog.splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith("## ")), None)
    match = HEADER.fullmatch(lines[start]) if start is not None else None
    if match is None:
        raise ValueError("First changelog entry must be '## MAJOR.MINOR.PATCH — YYYY-MM-DD'")
    date.fromisoformat(match[2])
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    notes = "\n".join(lines[start + 1:end]).strip()
    if not notes:
        raise ValueError("Release notes must not be empty")
    return f"v{match[1]}", notes + "\n"


def run(*args: str, input_text: str | None = None) -> str:
    return subprocess.run(args, input=input_text, capture_output=True, text=True, check=True).stdout


def version(tag: str) -> tuple[int, ...]:
    return tuple(map(int, tag[1:].split(".")))


def planned_release(before: str, commit: str) -> tuple[str, str] | None:
    if not SHA.fullmatch(before) or not SHA.fullmatch(commit):
        raise ValueError("A main push requires its full before and checked commit SHAs")
    if run("git", "rev-parse", "HEAD").strip() != commit:
        raise ValueError("Checkout does not match the checked commit")
    changelog = run("git", "show", f"{commit}:CHANGELOG.md")
    tag, notes = release_notes(changelog)
    if before == INITIAL_PUSH:
        return tag, notes
    if run("git", "ls-tree", before, "--", "CHANGELOG.md").strip() == "":
        return tag, notes
    previous = run("git", "show", f"{before}:CHANGELOG.md")
    previous_tag, previous_notes = release_notes(previous)
    if tag == previous_tag and notes == previous_notes:
        return None
    if version(tag) <= version(previous_tag):
        raise ValueError("Preserve the previous release entry and choose a higher version")
    return tag, notes


def remote_tag_commit(repo: str, tag: str) -> str | None:
    ref = f"refs/tags/{tag}"
    matches = json.loads(run("gh", "api", f"repos/{repo}/git/matching-refs/tags/{tag}"))
    obj = next((match["object"] for match in matches if match["ref"] == ref), None)
    if obj is None:
        return None
    seen = set()
    while obj["type"] == "tag":
        sha = obj["sha"]
        if not SHA.fullmatch(sha) or sha in seen:
            raise ValueError(f"Invalid annotated tag chain for {tag}")
        seen.add(sha)
        obj = json.loads(run("gh", "api", f"repos/{repo}/git/tags/{sha}"))["object"]
    if obj["type"] != "commit" or not SHA.fullmatch(obj["sha"]):
        raise ValueError(f"{tag} does not resolve to a commit")
    return obj["sha"]


def verify_release(release: dict, tag: str, notes: str) -> None:
    if release["draft"]:
        raise ValueError(f"An unfinished draft exists for {tag}; review it before retrying")
    if (release["tag_name"] != tag or release["prerelease"]
            or (release["body"] or "").rstrip("\r\n") != notes.rstrip("\n")):
        raise ValueError(f"Published release metadata for {tag} differs from the checked changelog")


def verify_tag(repo: str, tag: str, commit: str) -> None:
    if remote_tag_commit(repo, tag) != commit:
        raise ValueError(f"Remote tag {tag} does not match checked commit {commit}")


def publish(tag: str, notes: str, repo: str, commit: str) -> str:
    pages = json.loads(run("gh", "api", "--paginate", "--slurp", f"repos/{repo}/releases"))
    releases = [release for page in pages for release in page]
    published = next((release for release in releases if release["tag_name"] == tag), None)
    if published is not None:
        verify_release(published, tag, notes)
        verify_tag(repo, tag, commit)
        return f"{tag} is already published at {commit}"

    remote_commit = remote_tag_commit(repo, tag)
    if remote_commit is None:
        run("gh", "api", "--method", "POST", f"repos/{repo}/git/refs",
            "-f", f"ref=refs/tags/{tag}", "-f", f"sha={commit}")
    elif remote_commit != commit:
        raise ValueError(f"Remote tag {tag} points to another commit; choose a new version")
    verify_tag(repo, tag, commit)

    newer_release_exists = any(
        not release["draft"]
        and not release["prerelease"]
        and TAG.fullmatch(release["tag_name"])
        and version(release["tag_name"]) > version(tag)
        for release in releases
    )
    latest = ["--latest=false"] if newer_release_exists else []
    result = run(
        "gh", "release", "create", tag, "--repo", repo, "--verify-tag",
        "--title", tag, "--notes-file", "-", *latest, input_text=notes,
    )
    release = json.loads(run("gh", "api", f"repos/{repo}/releases/tags/{tag}"))
    verify_release(release, tag, notes)
    verify_tag(repo, tag, commit)
    return result.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Validate notes without publishing")
    mode.add_argument("--plan", action="store_true", help="Check the release intent of this push without publishing")
    args = parser.parse_args()
    try:
        if args.check:
            tag, _ = release_notes(Path("CHANGELOG.md").read_text(encoding="utf-8"))
            print(f"{tag} release notes validated")
        else:
            commit = os.environ["GITHUB_SHA"]
            candidate = planned_release(os.environ["PUSH_BEFORE"], commit)
            if candidate is None:
                print("This push does not introduce a release")
            elif args.plan:
                print(f"{candidate[0]} release planned at {commit}")
            else:
                print(publish(*candidate, os.environ["GITHUB_REPOSITORY"], commit))
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as error:
        detail = error.stderr if isinstance(error, subprocess.CalledProcessError) else str(error)
        parser.exit(1, f"error: {detail}\n")


if __name__ == "__main__":
    main()
