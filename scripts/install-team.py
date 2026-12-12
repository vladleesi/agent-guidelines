#!/usr/bin/env python3
"""Install repository-local team profiles and skills from a verified commit."""

import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import subprocess
import sys
import tempfile
import tomllib

from sync import git, read_output


HOSTS = {
    "codex": (".codex/agents", ".agents/skills", "toml"),
    "claude": (".claude/agents", ".claude/skills", "md"),
}
ROLES = ("architect", "implementer", "reviewer")
SKILLS = tuple(PurePosixPath("skills", name) for name in ("deliver-change", "verify-change"))
CODEX_SKILLS = Path(HOSTS["codex"][1])
CLAUDE_SKILLS = Path(HOSTS["claude"][1])
NOTICE = Path("AGENT-GUIDELINES-LICENSE")


def install_routes(hosts):
    routes = [(PurePosixPath("LICENSE"), NOTICE)]
    skills = CODEX_SKILLS if "codex" in hosts else CLAUDE_SKILLS
    routes.extend((skill, skills / skill.name) for skill in SKILLS)
    for host in hosts:
        agents, _, extension = HOSTS[host]
        for role in ROLES:
            filename = f"change-{role}.{extension}"
            routes.append((PurePosixPath("adapters", host, filename), Path(agents, filename)))
    return routes


def pinned_outputs(commit, routes):
    # Read the verified Git tree, with no dependence on the checkout's working files.
    verified = git("rev-parse", "--verify", "HEAD").decode().strip()
    if commit != verified:
        raise ValueError("Source checkout does not match the verified full commit.")
    paths = sorted({source.as_posix() for source, _ in routes})
    tree = git("ls-tree", "-r", "-z", verified, "--", *paths)
    files = {}
    for record in tree.split(b"\0")[:-1]:
        metadata, raw_path = record.split(b"\t", 1)
        mode, kind, blob = metadata.split()
        name = raw_path.decode("utf-8")
        if (
            kind != b"blob"
            or mode not in (b"100644", b"100755")
            or "\\" in name
            or ":" in name
            or any(part in ("", ".", "..") for part in name.split("/"))
        ):
            raise ValueError(f"Unsupported path in the pinned team files: {name}")
        files[PurePosixPath(name)] = git("cat-file", "blob", blob.decode("ascii"))

    outputs = {}
    for source, destination in routes:
        required = source / "SKILL.md" if source in SKILLS else source
        if required not in files:
            raise ValueError(f"The verified commit does not contain {required}.")
        for path, content in files.items():
            if path == source or source in path.parents:
                output = destination if path == source else destination / path.relative_to(source)
                outputs[output] = content
    return outputs


def checked_destination(root, relative):
    for parent in reversed(relative.parents):
        directory = root / parent
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise ValueError(f"Expected a local directory at {parent}")
    return root / relative


def read_destination(root, relative):
    return read_output(checked_destination(root, relative))


def profile_override(relative, installed, expected):
    """Only model and effort are local. Keep permissions and instructions pinned."""
    if relative.parent == Path(HOSTS["codex"][0]):
        try:
            local = tomllib.loads(installed.decode())
            pinned = tomllib.loads(expected.decode())
        except ValueError:
            return False
        for key in ("model", "model_reasoning_effort"):
            value = local.pop(key, None)
            if not isinstance(value, str) or not value.strip() or key not in pinned:
                return False
            del pinned[key]
        return local == pinned
    if relative.parent == Path(HOSTS["claude"][0]):
        # Match only simple scalar values in the two frontmatter fields. Never
        # treat arbitrary YAML or lines in the instructions as a model override.
        def normalize(content):
            header, separator, body = content.partition(b"\n---\n")
            return re.subn(
                rb"(?m)^(model|effort): [A-Za-z0-9][A-Za-z0-9_./:\[\]-]*$",
                rb"\1:", header,
            ), separator, body
        return normalize(installed) == normalize(expected)
    return False


def existing_notice(root, expected):
    folder = root / "LICENSES"
    if not os.path.lexists(root / NOTICE) and not folder.is_symlink() and folder.is_dir():
        for path in sorted(folder.iterdir()):
            if (not path.is_symlink() and path.is_file() and path.stat().st_size == len(expected)
                    and path.read_bytes() == expected):
                return path.relative_to(root)
    return NOTICE


def check_single_host(root, host):
    # Check for a second local copy without following an unselected host's links.
    other = "claude" if host == "codex" else "codex"
    folder = root / HOSTS[other][1]
    if folder.parent.is_symlink() or folder.is_symlink():
        return
    if any(os.path.lexists(folder / skill.name) for skill in SKILLS):
        raise ValueError(f"Found team skills for {other}. Use 'both' to share them.")


def check_git_symlinks(root):
    enabled = subprocess.check_output(
        ["git", "config", "--type=bool", "--default=true", "--get", "core.symlinks"],
        cwd=root, text=True,
    ).strip()
    if enabled != "true":
        raise ValueError("core.symlinks=false. Use a symlink-enabled checkout or install one host.")


def probe_symlink(root):
    with tempfile.TemporaryDirectory(dir=root, prefix=".agent-guidelines-") as staging:
        try:
            Path(staging, "target").mkdir()
            os.symlink("target", Path(staging, "probe"), target_is_directory=True)
        except OSError as error:
            raise ValueError(f"Sharing skills requires directory symlinks: {error}") from error


def check_copy(directory, files, *, allow_missing=False):
    """Reject unexpected entries, redirects and local edits before sharing."""
    directories = {parent for path in files for parent in path.parents}
    for relative in sorted(directories):
        folder = directory / relative
        if allow_missing and not os.path.lexists(folder):
            continue
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError(f"Expected a local directory at {folder}")
        for entry in folder.iterdir():
            path = entry.relative_to(directory)
            if path not in files and path not in directories:
                raise ValueError(f"Preserve the extra entry before sharing skills: {entry}")
    for path, expected in files.items():
        content = read_output(directory / path)
        if allow_missing and content is None:
            continue
        if content != expected:
            raise ValueError(f"Review the existing skill before sharing: {directory / path}")


def skill_snapshot(folder):
    """Record every entry without following links or loading large assets into memory."""
    entries = {}
    pending = [folder]
    while pending:
        path = pending.pop()
        mode = path.lstat().st_mode
        if path.name.lower() == ".git" or (stat.S_ISDIR(mode) and os.path.ismount(path)):
            raise ValueError(f"Cannot merge a repository or mount: {path}")
        if stat.S_ISDIR(mode):
            pending.extend(path.iterdir())
            digest = None
        elif stat.S_ISREG(mode):
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").digest()
        else:
            raise ValueError(f"Expected a local file or directory at {path}")
        entries[path.relative_to(folder)] = mode, digest
    if Path("SKILL.md") not in entries or not stat.S_ISREG(entries[Path("SKILL.md")][0]):
        raise ValueError(f"Missing skill manifest: {folder / 'SKILL.md'}")
    return entries


def link_target(relative):
    shared = CODEX_SKILLS / relative.relative_to(CLAUDE_SKILLS)
    return posixpath.relpath(shared.as_posix(), relative.parent.as_posix())


def check_link(path, relative):
    if not path.is_symlink() or os.readlink(path) != link_target(relative):
        raise ValueError(f"Expected {relative} to link to {link_target(relative)!r}")


def verify_duplicates(directory, shared, copies):
    # A folder swap may contain both old copies and previously installed links.
    # A per-skill swap has just one copy at ".".
    for folder in (directory, shared):
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError(f"Expected a local directory at {folder}")
    if "." not in copies and {p.name for p in directory.iterdir()} != copies.keys():
        raise ValueError(f"Skills changed during migration: {directory}")
    for name, entries in copies.items():
        if entries is None:
            check_link(directory / name, CLAUDE_SKILLS / name)
        else:
            for path in (directory / name, shared / name):
                if skill_snapshot(path) != entries:
                    raise ValueError(f"Skill contents or permissions changed: {path}")


def replace_copy(destination, target, shared, copies):
    # Keep the original recoverable until the link and target have both been checked.
    staging = Path(tempfile.mkdtemp(dir=destination.parent, prefix=".agent-guidelines-"))
    saved = staging / "original"
    try:
        destination.rename(saved)
        try:
            verify_duplicates(saved, shared, copies)
            os.symlink(target, destination, target_is_directory=True)
        except (OSError, ValueError):
            if not os.path.lexists(destination):
                saved.rename(destination)
            raise
        verify_duplicates(saved, shared, copies)
        if not destination.is_symlink() or os.readlink(destination) != target:
            raise ValueError(f"Link changed during migration: {destination}")
        # Remove only verified entries. Never recursively delete a consumer directory.
        for name, entries in copies.items():
            if entries is None:
                (saved / name).unlink()
            else:
                for relative, (mode, _) in sorted(entries.items(), reverse=True):
                    path = saved / name / relative
                    if stat.S_ISDIR(mode):
                        path.rmdir()
                    else:
                        path.unlink()
        if "." not in copies:
            saved.rmdir()
    finally:
        if os.path.lexists(saved):
            print(f"Review the saved skill at {saved}", file=sys.stderr)
        else:
            staging.rmdir()


def check_interrupted(directory):
    if not directory.is_symlink() and directory.is_dir():
        for staging in directory.glob(".agent-guidelines-*"):
            saved = staging / "original"
            if not staging.is_symlink() and os.path.lexists(saved):
                raise ValueError(f"Review and move this saved skill outside the project: {saved}")


def ignored_files(root, name, entries):
    # A directory-only ignore pattern stops matching when replaced by a link.
    # Also avoid dropping a tracked copy in favor of an ignored target.
    pairs = [
        (os.fsencode((CLAUDE_SKILLS / name / path).as_posix()),
         os.fsencode((CODEX_SKILLS / name / path).as_posix()))
        for path, (mode, _) in entries.items() if stat.S_ISREG(mode)
    ]
    result = subprocess.run(
        ["git", "--no-optional-locks", "check-ignore", "-z", "--stdin"], cwd=root,
        input=b"".join(path + b"\0" for pair in pairs for path in pair), stdout=subprocess.PIPE,
    )
    if result.returncode not in (0, 1):
        raise ValueError(f"Cannot verify Git exclusions for {name}")
    ignored = set(result.stdout.split(b"\0"))
    for claude, codex in pairs:
        if (claude in ignored) != (codex in ignored):
            raise ValueError(f"Git exclusions differ for {name}. Review before sharing.")
    return bool(result.stdout)


def choose_layout(folder, shared, layout, team):
    if layout == "skills":
        return layout, team
    claude = {p.name for p in folder.iterdir()} if folder.exists() else set()
    codex = {p.name for p in shared.iterdir()} if shared.exists() else set()
    names = team | {name for name in claude & codex if not name.startswith(".")}
    if layout == "folder" and claude - names:
        raise ValueError(f"Preserve Claude-only entries before sharing: {sorted(claude - names)}")
    if layout is None:
        # Respect host-only skills and existing per-skill link installations.
        separate = bool((claude | codex) - names)
        linked = claude and all((folder / name).is_symlink() for name in claude)
        layout = "skills" if separate or linked else "folder"
    return layout, names


def plan_links(root, outputs, layout):
    check_git_symlinks(root)
    folder = checked_destination(root, CLAUDE_SKILLS)
    shared = checked_destination(root, CODEX_SKILLS)
    check_interrupted(folder.parent)
    if folder.is_symlink():
        check_link(folder, CLAUDE_SKILLS)
        if layout == "skills":
            raise ValueError(f"Remove the {CLAUDE_SKILLS} link before choosing per-skill links.")
        return {}
    check_interrupted(folder)
    team = {skill.name for skill in SKILLS}
    layout, names = choose_layout(folder, shared, layout, team)
    pending = {}
    copies = {}
    for name in sorted(names):
        relative = CLAUDE_SKILLS / name
        destination = folder / name
        source = shared / name
        if destination.is_symlink():
            check_link(destination, relative)
            if name not in team:
                skill_snapshot(source)
            copies[name] = None
            continue
        if name in team:
            package = CODEX_SKILLS / name
            files = {path.relative_to(package): data for path, data in outputs.items()
                     if package in path.parents}
            check_copy(source, files, allow_missing=True)
            if not destination.exists():
                pending[relative] = None
                continue
            check_copy(destination, files)
        entries = skill_snapshot(destination)
        if name in team:
            for path, (mode, _) in entries.items():
                other = source / path
                if other.exists() and other.lstat().st_mode != mode:
                    raise ValueError(f"Review different permissions at {other}")
        else:
            if skill_snapshot(source) != entries:
                raise ValueError(f"Review different copies of {name} or use --link-claude-skills.")
            if ignored_files(root, name, entries) and layout != "folder":
                print(f"Keeping ignored skill private in each host: {name}")
                continue
        copies[name] = entries
        pending[relative] = {".": entries}
    if layout == "folder":
        return {CLAUDE_SKILLS: copies if folder.exists() else None}
    return pending


def install(root, outputs, both, layout, dry_run):
    # Check both hosts for conflicts before changing either.
    missing = {}
    for relative, expected in outputs.items():
        if relative == NOTICE:
            relative = existing_notice(root, expected)
        installed = read_destination(root, relative)
        if installed is None:
            missing[relative] = expected
        elif installed != expected:
            if not profile_override(relative, installed, expected):
                raise ValueError(f"Review the existing file before installation: {relative}")
            print(f"Keep local model and effort in {relative}")
    pending = plan_links(root, outputs, layout) if both else {}
    if dry_run:
        for relative in missing:
            print(f"Create {relative}")
        for relative, copies in pending.items():
            action = "Replace" if copies is not None else "Link"
            print(f"{action} {relative} -> {link_target(relative)}")
            if relative == CLAUDE_SKILLS:
                print("Both hosts will see all current and future skills in this folder.")
        if not missing and not pending:
            print("Already installed.")
        return
    if pending:
        probe_symlink(root)

    for relative, expected in missing.items():
        if read_destination(root, relative) == expected:
            continue
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(
            dir=destination.parent, prefix=".agent-guidelines-"
        ) as staging:
            staged = Path(staging) / "content"
            staged.write_bytes(expected)
            # Publish a complete file without overwriting a concurrent write.
            try:
                os.link(staged, destination)
            except FileExistsError:
                if read_destination(root, relative) != expected:
                    raise ValueError(f"Review the file created during installation: {relative}") from None

    # Link only after the shared copies are complete.
    for relative, copies in pending.items():
        destination = checked_destination(root, relative)
        target = link_target(relative)
        if copies is not None:
            shared = checked_destination(root, CODEX_SKILLS / relative.relative_to(CLAUDE_SKILLS))
            replace_copy(destination, target, shared, copies)
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(target, destination, target_is_directory=True)
        except FileExistsError:
            check_link(destination, relative)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit", help="Verified full commit SHA of the source checkout")
    parser.add_argument(
        "host", choices=(*HOSTS, "both"), nargs="?", default="both",
        help="Default: both. Share a folder when skills match, or link individual skills."
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing")
    layout = parser.add_mutually_exclusive_group()
    layout.add_argument(
        "--link-claude-skills",
        dest="layout", action="store_const", const="skills",
        help="Link only the two team skills and leave other skills separate",
    )
    layout.add_argument(
        "--link-claude-skills-folder",
        dest="layout", action="store_const", const="folder",
        help="Share all current and future skills between both hosts",
    )
    args = parser.parse_args()
    try:
        root = Path.cwd()
        top_level = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], cwd=root, text=True
        ).rstrip("\n")
        if Path(top_level).resolve() != root:
            raise ValueError("Run from the consumer repository root.")
        both = args.host == "both"
        if not both:
            if args.layout:
                raise ValueError("A shared skill layout needs both hosts.")
            check_single_host(root, args.host)
        routes = install_routes(HOSTS if both else (args.host,))
        install(root, pinned_outputs(args.commit, routes), both, args.layout, args.dry_run)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
