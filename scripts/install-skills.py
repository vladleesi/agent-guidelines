#!/usr/bin/env python3
"""Install chosen vendor skills at reviewed commits for Codex and Claude Code.

Reads the catalog beside this script. Fetches each source at one full commit
without credentials, reads the skill from Git objects so no upstream code or
hook runs, and writes `.agents/skills/<name>` plus a lock file. Never installs
a plugin or an MCP server, and never updates on its own.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile


CATALOG = Path(__file__).resolve().with_name("external-skills.json")
REMOTE = "https://github.com/{}.git"
SKILLS = Path(".agents/skills")
CLAUDE = Path(".claude/skills")
LOCK = Path(".agents/external-skills.json")
NOTICES = Path("LICENSES")
SHA = re.compile(r"[0-9a-f]{40}")
NAME = re.compile(r"[a-z0-9][a-z0-9._-]*")
SPEC = re.compile(r"([\w.-]+/[\w.-]+):([\w./-]+)")
VERSION_TAG = re.compile(r"refs/tags/(?:[a-z-]+-)?v?(\d+(?:\.\d+)+)(\^\{\})?")


def run_git(directory, *args):
    """Run Git in `directory` with prompts, credential helpers and hooks off."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1")
    command = ["git", "-C", str(directory), "-c", "credential.helper=", "-c", "core.hooksPath=/dev/null", *args]
    result = subprocess.run(command, capture_output=True, env=env)
    if result.returncode:
        raise ValueError(f"git {args[0]} failed: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def resolve(names, catalog):
    """Expand presets, skill names and `owner/repo:path` into skills to install."""
    known = {name: (source, entry) for source, data in catalog["sources"].items()
             for name, entry in data["skills"].items()}
    chosen = {}
    for name in names:
        for item in catalog["presets"].get(name, [name]):
            spec = SPEC.fullmatch(item)
            if item in known:
                source, entry = known[item]
                skill = dict(entry, name=item, source=source)
            elif spec and spec[1] in catalog["sources"]:
                skill = {"name": PurePosixPath(spec[2]).name, "source": spec[1], "path": spec[2].strip("/"),
                         "work": "Describe the work this skill covers"}
            else:
                raise ValueError(f"Unknown skill or preset: {item}. Run --list, or pass owner/repo:path "
                                 "for a source in the catalog.")
            if NAME.fullmatch(skill["name"]) is None or ".." in PurePosixPath(skill["path"]).parts:
                raise ValueError(f"Unsafe skill name or path: {item}")
            if chosen.setdefault(skill["name"], skill) != skill:
                raise ValueError(f"Two skills share the name {skill['name']}")
    return list(chosen.values())


def read_source(source, commit, paths, license_name):
    """Fetch `source` at `commit`. Returns {path: {relative file: (bytes, executable)}} and the license bytes."""
    with tempfile.TemporaryDirectory() as temporary:
        run_git(temporary, "init", "--quiet", "--bare", "--template=")
        run_git(temporary, "fetch", "--quiet", "--depth", "1", REMOTE.format(source), commit)
        if run_git(temporary, "rev-parse", "--verify", "FETCH_HEAD^{commit}").decode().strip() != commit:
            raise ValueError(f"{source}: the fetched commit is not {commit}")
        trees = {}
        for path in paths:
            files = {}
            listing = run_git(temporary, "ls-tree", "-r", "-z", commit, "--", path + "/").decode()
            for record in filter(None, listing.split("\0")):
                meta, name = record.split("\t", 1)
                mode, kind, blob = meta.split()
                relative = PurePosixPath(name).relative_to(path)
                if kind != "blob" or mode not in ("100644", "100755") or ".." in relative.parts:
                    raise ValueError(f"{source}: {name} is a link, submodule or unsafe path")
                files[relative.as_posix()] = (run_git(temporary, "cat-file", "blob", blob), mode == "100755")
            if "SKILL.md" not in files:
                raise ValueError(f"{source}: no SKILL.md under {path} at {commit}")
            trees[path] = files
        return trees, run_git(temporary, "cat-file", "blob", f"{commit}:{license_name}")


def digest(files):
    """One hash over a skill's paths, modes and bytes."""
    total = hashlib.sha256()
    for name in sorted(files):
        content, executable = files[name]
        total.update(f"{name}\0{int(executable)}\0{len(content)}\0".encode() + content)
    return total.hexdigest()


def installed(folder):
    """The files of an installed skill in the same shape as `read_source` gives."""
    files = {}
    for path in sorted(folder.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"{path} is a link. Remove it and install again.")
        if path.is_file():
            files[path.relative_to(folder).as_posix()] = (path.read_bytes(), os.access(path, os.X_OK))
    return files


def real_directory(root, relative):
    """`root / relative`, refusing a link anywhere on the way so writes stay in the project."""
    path = root
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"{path} is a link. Install into a real directory.")
    return path


def write_skill(folder, files):
    if folder.exists():
        shutil.rmtree(folder)
    for name, (content, executable) in files.items():
        output = folder / name
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(content)
        output.chmod(0o755 if executable else 0o644)


def link_claude(root, names):
    """Share the skills with Claude Code. Returns notes for the report."""
    claude = root / CLAUDE
    try:
        if claude.is_symlink():
            if claude.resolve() == (root / SKILLS).resolve():
                return []
            return [f"{CLAUDE} links elsewhere. Link each skill there yourself."]
        if not claude.exists():
            claude.parent.mkdir(parents=True, exist_ok=True)
            claude.symlink_to(Path("..", *SKILLS.parts))
            return [f"Linked {CLAUDE} to {SKILLS} for Claude Code."]
        notes = []
        for name in names:
            link = claude / name
            if link.is_symlink() and link.resolve() == (root / SKILLS / name).resolve():
                continue
            if link.exists() or link.is_symlink():
                notes.append(f"{CLAUDE / name} already exists and was left alone.")
            else:
                link.symlink_to(Path("..", "..", *SKILLS.parts, name))
                notes.append(f"Linked {CLAUDE / name} for Claude Code.")
        return notes
    except OSError as error:
        return [f"Could not link {CLAUDE} ({error}). Copy the skill folders there instead."]


def apply_settings(root, settings, dry_run):
    notes = []
    for setting in settings:
        path = root / setting["path"]
        if not path.exists():
            if not dry_run:
                path.write_text(json.dumps(setting["json"], indent=2) + "\n", encoding="utf-8")
            notes.append(f"Wrote {setting['path']}, which {setting['why']}.")
            continue
        try:
            current = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            current = None
        if not isinstance(current, dict) or any(current.get(key) != value for key, value in setting["json"].items()):
            notes.append(f"Set {json.dumps(setting['json'])} in {setting['path']} yourself: it {setting['why']}.")
    return notes


def read_lock(root):
    path = root / LOCK
    if not path.exists():
        return {}
    lock = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(lock, dict) or not isinstance(lock.get("skills"), dict):
        raise ValueError(f"Invalid {LOCK}")
    return lock["skills"]


def install(root, names, catalog, pins, *, update=False, dry_run=False, out=print):
    skills = resolve(names, catalog)
    for source, commit in pins.items():
        if source not in catalog["sources"] or SHA.fullmatch(commit) is None:
            raise ValueError(f"--pin needs a catalog source and a full commit SHA: {source}={commit}")
    commits = {source: pins.get(source, data["commit"]) for source, data in catalog["sources"].items()}
    real_directory(root, SKILLS)
    real_directory(root, NOTICES)
    lock = read_lock(root)
    if dry_run:
        for skill in skills:
            out(f"Would install {skill['name']} from {skill['source']} at {commits[skill['source']]}")
        return 0
    plan = []
    for source in sorted({skill["source"] for skill in skills}):
        wanted = [skill for skill in skills if skill["source"] == source]
        trees, license_text = read_source(source, commits[source], [skill["path"] for skill in wanted],
                                          catalog["sources"][source]["license"])
        plan.append((source, license_text, [(skill, trees[skill["path"]]) for skill in wanted]))
    # Check every destination before the first write, so a refusal changes nothing.
    for source, _, entries in plan:
        for skill, files in entries:
            folder = real_directory(root, SKILLS / skill["name"])
            if folder.exists() and installed(folder) != files and not update:
                raise ValueError(f"{SKILLS / skill['name']} differs from {source} at {commits[source]}. "
                                 "Review the difference, then pass --update once it is approved.")
    notes = []
    for source, license_text, entries in plan:
        for skill, files in entries:
            folder = root / SKILLS / skill["name"]
            state = "Kept" if folder.exists() and installed(folder) == files else "Installed"
            if state == "Installed":
                write_skill(folder, files)
            lock[skill["name"]] = {"source": source, "commit": commits[source], "path": skill["path"],
                                   "sha256": digest(files)}
            out(f"{state} {skill['name']} from {source} at {commits[source]}")
        notice = root / NOTICES / (source.replace("/", "-") + ".txt")
        if not notice.exists() or update:
            notice.parent.mkdir(parents=True, exist_ok=True)
            notice.write_bytes(license_text)
        notes.extend(apply_settings(root, catalog["sources"][source].get("settings", []), dry_run))
        notes.extend(catalog["sources"][source].get("notes", []))
    (root / LOCK).write_text(json.dumps({"skills": dict(sorted(lock.items()))}, indent=2) + "\n", encoding="utf-8")
    notes.extend(link_claude(root, [skill["name"] for skill in skills]))
    for note in notes:
        out(note)
    out("\nAdd these rows to the External skills table in AGENTS.md:\n")
    for skill in skills:
        name = f"`{skill['name']}`" + (f", run with `{skill['run']}`" if "run" in skill else "")
        out(f"| {skill['work']} | {name} | {skill['source']} `{commits[skill['source']]}` |")
    return 0


def check(root, out=print):
    """Compare installed skills with the lock, offline. Returns 1 on any difference."""
    failures = 0
    for name, entry in sorted(read_lock(root).items()):
        folder = root / SKILLS / name
        if not folder.is_dir() or folder.is_symlink():
            out(f"{name}: missing from {SKILLS}")
            failures += 1
        elif digest(installed(folder)) != entry["sha256"]:
            out(f"{name}: differs from {entry['source']} at {entry['commit']}")
            failures += 1
    if not failures:
        out("Installed skills match their pins.")
    return int(bool(failures))


def newest(source, track):
    """The newest upstream commit and its label, read without credentials."""
    with tempfile.TemporaryDirectory() as temporary:
        listing = run_git(temporary, "ls-remote", REMOTE.format(source), "HEAD", "refs/tags/*").decode()
    head, tags = None, {}
    for line in listing.splitlines():
        commit, ref = line.split("\t", 1)
        tag = VERSION_TAG.fullmatch(ref)
        if ref == "HEAD":
            head = commit
        elif tag:
            version = tuple(map(int, tag[1].split(".")))
            # An annotated tag lists its own object first, then the commit as `^{}`.
            if tag[2] or version not in tags:
                tags[version] = (commit, ref.removeprefix("refs/tags/").removesuffix("^{}"))
    if track == "tags" and tags:
        return tags[max(tags)]
    return head, "the default branch"


def updates(root, catalog, out=print):
    """Report sources with something newer than the installed pin. Changes nothing."""
    pinned = {}
    for entry in read_lock(root).values():
        pinned.setdefault(entry["source"], set()).add(entry["commit"])
    found = 0
    for source, commits in sorted(pinned.items()):
        track = catalog["sources"].get(source, {}).get("track", "head")
        try:
            commit, label = newest(source, track)
        except ValueError as error:
            out(f"{source}: the check could not run ({error})")
            continue
        if commit and commits != {commit}:
            found += 1
            out(f"{source}: pinned {', '.join(sorted(commits))}, newer is {label} at {commit}. "
                f"See https://github.com/{source}")
    if not found:
        out("No newer versions found.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", help="Presets, skill names, or owner/repo:path for a catalog source")
    parser.add_argument("--target", default=".", help="Project root (default: current directory)")
    parser.add_argument("--list", action="store_true", help="Show presets and skills, then exit")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be installed without fetching")
    parser.add_argument("--update", action="store_true", help="Replace an installed skill that differs")
    parser.add_argument("--pin", action="append", default=[], metavar="OWNER/REPO=SHA",
                        help="Use this reviewed commit instead of the catalog's")
    parser.add_argument("--check", action="store_true", help="Verify installed skills against the lock, offline")
    parser.add_argument("--updates", action="store_true", help="Report newer upstream versions, changing nothing")
    args = parser.parse_args(argv)
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    root = Path(args.target).resolve()
    try:
        if args.list:
            for name, members in catalog["presets"].items():
                print(f"{name}: {' '.join(members)}")
            for source, data in catalog["sources"].items():
                print(f"{source} at {data['commit']}: {' '.join(data['skills']) or 'pass owner/repo:path'}")
            return 0
        if args.check:
            return check(root)
        if args.updates:
            return updates(root, catalog)
        if not args.names:
            parser.error("name a preset or skill, or pass --list")
        if not root.is_dir():
            raise ValueError(f"{root} is not a directory")
        pins = dict(pin.split("=", 1) for pin in args.pin if "=" in pin)
        if len(pins) != len(args.pin):
            raise ValueError("--pin takes OWNER/REPO=SHA")
        return install(root, args.names, catalog, pins, update=args.update, dry_run=args.dry_run)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
