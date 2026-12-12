#!/usr/bin/env python3
"""Install repository-local team profiles and skills from a verified commit."""

import argparse
import os
from pathlib import Path, PurePosixPath
import posixpath
import subprocess
import sys
import tempfile

from sync import git, read_output


HOSTS = {
    "codex": (".codex/agents", ".agents/skills", "toml"),
    "claude": (".claude/agents", ".claude/skills", "md"),
}
ROLES = ("architect", "implementer", "reviewer")
SKILLS = tuple(PurePosixPath("skills", name) for name in ("deliver-change", "verify-change"))


def install_routes(hosts, link_claude_skills):
    routes = [(PurePosixPath("LICENSE"), Path("AGENT-GUIDELINES-LICENSE"))]
    links = {}
    for host in hosts:
        agents, skills, extension = HOSTS[host]
        for role in ROLES:
            filename = f"change-{role}.{extension}"
            routes.append((PurePosixPath("adapters", host, filename), Path(agents, filename)))
        for skill in SKILLS:
            destination = Path(skills, skill.name)
            if host == "claude" and link_claude_skills:
                shared = PurePosixPath(HOSTS["codex"][1], skill.name)
                links[destination] = posixpath.relpath(shared, skills)
            else:
                routes.append((skill, destination))
    return routes, links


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


def read_link(root, relative):
    path = checked_destination(root, relative)
    if path.is_symlink():
        return os.readlink(path)
    if path.exists():
        raise ValueError(f"Preserve local changes and move {relative} aside before linking")
    return None


def install(root, outputs, links):
    # Check both hosts for conflicts before changing either.
    for relative, expected in outputs.items():
        installed = read_destination(root, relative)
        if installed is not None and installed != expected:
            raise ValueError(f"Review the existing file before installation: {relative}")
    for relative, target in links.items():
        linked = read_link(root, relative)
        if linked is not None and linked != target:
            raise ValueError(f"Expected {relative} to link to {target!r}, found {linked!r}")

    for relative, expected in outputs.items():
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
    for relative, target in links.items():
        if read_link(root, relative) == target:
            continue
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(target, destination, target_is_directory=True)
        except FileExistsError:
            if read_link(root, relative) != target:
                raise ValueError(f"Review the link created during installation: {relative}") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit", help="Verified full commit SHA of the source checkout")
    parser.add_argument(
        "host", choices=(*HOSTS, "both"), nargs="?", default="both", help="Default: both"
    )
    parser.add_argument(
        "--link-claude-skills",
        action="store_true",
        help="With both hosts, link each Claude Code skill directory to its Codex copy",
    )
    args = parser.parse_args()
    try:
        root = Path.cwd()
        top_level = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], cwd=root, text=True
        ).rstrip("\n")
        if Path(top_level).resolve() != root:
            raise ValueError("Run from the consumer repository root.")
        if args.link_claude_skills and args.host != "both":
            raise ValueError("--link-claude-skills needs both hosts: the links point to the Codex copies.")
        hosts = HOSTS if args.host == "both" else (args.host,)
        routes, links = install_routes(hosts, args.link_claude_skills)
        install(root, pinned_outputs(args.commit, routes), links)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
