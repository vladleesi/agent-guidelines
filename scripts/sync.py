#!/usr/bin/env python3
"""Sync pinned guidelines into AGENTS.md and optional task files."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


SOURCE = Path(__file__).resolve().parents[1]
START = b"<!-- agent-guidelines:begin -->"
END = b"<!-- agent-guidelines:end -->"
MANIFEST = ".agent-guidelines.json"
PENDING = ".agent-guidelines.pending"
RELEASE = re.compile(r"v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", re.ASCII)
MODULE = re.compile(r"[a-z][a-z0-9-]*", re.ASCII)
BASELINE = "agent-workflow"
TASK_DIR = Path("docs/agent-guidance")
REMOVED = {"delivery": "git ci release deployment"}


def git(*args: str) -> bytes:
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(SOURCE), *args], capture_output=True, check=False
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"Cannot read release from source checkout: {detail}")
    return result.stdout


def read_output(path: Path) -> bytes | None:
    if path.is_symlink():
        raise ValueError(f"Refusing to replace symlink: {path}")
    if path.exists() and not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return path.read_bytes() if path.exists() else None


def block_span(original: bytes) -> tuple[int, int] | None:
    """Locate a single, correctly delimited managed block, if present."""
    if START not in original and END not in original:
        return None
    if original.count(START) != 1 or original.count(END) != 1:
        raise ValueError("Expected one matching pair of managed markers")
    start = original.index(START)
    end = original.index(END) + len(END)
    if end < start or (start and original[start - 1:start] != b"\n"):
        raise ValueError("Managed markers must be ordered and on their own lines")
    if not original[start + len(START):].startswith((b"\n", b"\r\n")):
        raise ValueError("Begin marker must be on its own line")
    end_start = end - len(END)
    if end_start and original[end_start - 1:end_start] != b"\n":
        raise ValueError("End marker must be on its own line")
    if original[end:] and not original[end:].startswith((b"\n", b"\r\n")):
        raise ValueError("End marker must be on its own line")
    return start, end


def replace_block(original: bytes, block: bytes) -> bytes:
    """Preserve every byte outside a single, correctly delimited managed block."""
    span = block_span(original)
    if span is None:
        separator = b"" if not original or original.endswith(b"\n\n") else (
            b"\n" if original.endswith(b"\n") else b"\n\n"
        )
        return original + separator + block + b"\n"
    start, end = span
    return original[:start] + block + original[end:]


def size_report(content: bytes, max_lines: int | None, max_bytes: int | None = None) -> str:
    """Report always-loaded AGENTS.md lines; enforce the limit only when one is given."""
    total = len(content.splitlines())
    span = block_span(content)
    if span is None:
        report = f"AGENTS.md: {total} lines (no shared block)"
    else:
        shared = len(content[span[0]:span[1]].splitlines())
        report = f"AGENTS.md: {total} lines (shared block {shared}, local {total - shared})"
    if max_lines is not None and total > max_lines:
        raise ValueError(f"{report} exceeds --max-lines {max_lines}; route narrow rules to task files")
    if max_bytes is not None:
        report += f", {len(content)} bytes"
        if len(content) > max_bytes:
            raise ValueError(f"{report} exceeds --max-bytes {max_bytes}")
    return report


def route_table(commit: str, tasks: dict[str, bytes]) -> str:
    """Use the same pinned recipe for manual placement and managed sync."""
    recipe = git("show", f"{commit}:docs/design.md").decode()
    match = re.search(r"^```markdown\n(## Local task guidance\n.*?)\n```$", recipe, re.M | re.S)
    if not match or START.decode() in match[1] or END.decode() in match[1]:
        raise ValueError("Missing or invalid pinned routing table")
    lines = []
    remaining = set(tasks)
    for line in match[1].splitlines():
        row = re.fullmatch(r"\| [^|]+ \| `docs/agent-guidance/([a-z][a-z0-9-]*)\.md` \|", line)
        if row:
            if row[1] not in tasks:
                continue
            if row[1] not in remaining:
                raise ValueError(f"Duplicate task route for {row[1]}")
            remaining.remove(row[1])
        elif "docs/agent-guidance/" in line:
            raise ValueError(f"Malformed task route: {line}")
        lines.append(line)
    if remaining:
        raise ValueError(f"Missing task routes: {sorted(remaining)}")
    return "\n".join(lines)


def split_module(name: str, content: str) -> tuple[str, bytes | None]:
    title, *sections = re.split(r"^## ", content, flags=re.M)
    if len(sections) not in (1, 2) or len(title.strip().splitlines()) != 1:
        raise ValueError(f"Invalid module sections in {name}")
    heading, _, core = sections[0].partition("\n")
    if heading != "Core" or not core.strip():
        raise ValueError(f"Invalid Core in {name}")
    root = title.strip() + "\n\n" + core.strip()
    if len(sections) == 1:
        return root, None
    heading, _, body = sections[1].partition("\n")
    if heading != "Task guidance" or not body.strip():
        raise ValueError(f"Invalid Task guidance in {name}")
    return root, START + f"\n{title.strip()}\n\n{body.strip()}\n".encode() + END


def compose_files(ref: str, commit: str, modules: list[str], layout: str) -> tuple[bytes, dict[str, bytes]]:
    parts = [
        START.decode(),
        "# Shared coding guidelines",
        f"Source: vladleesi/agent-guidelines {ref} ({commit}).",
        "Generated section: update with scripts/sync.py; keep local rules outside it.",
        "Apply these guidelines to relevant work in this directory and its descendants.",
        "Explicit project-specific rules outside this section and more specific",
        "directory instructions take precedence over these shared defaults.",
    ]
    tasks = {}
    for name in modules:
        if not isinstance(name, str) or not MODULE.fullmatch(name):
            raise ValueError(f"Invalid module name: {name!r}")
        if not git("ls-tree", "--name-only", commit, "--", f"modules/{name}.md").strip():
            hint = f"; select {REMOVED[name]} instead" if name in REMOVED else ""
            raise ValueError(f"Module {name!r} is not in the selected release{hint}")
        content = git("show", f"{commit}:modules/{name}.md").decode("utf-8").strip()
        if not content.startswith("# ") or START.decode() in content or END.decode() in content:
            raise ValueError(f"Invalid module content: {name}")
        if layout == "routed":
            content, task = split_module(name, content)
            if task:
                tasks[name] = task
        parts.extend(["", content])
    if tasks:
        parts.extend(["", route_table(commit, tasks)])
    parts.extend(["", END.decode()])
    return "\n".join(parts).encode("utf-8"), tasks


def compose(ref: str, commit: str, modules: list[str]) -> bytes:
    return compose_files(ref, commit, modules, "inline")[0]


def task_directory(target: Path, *, create: bool = False) -> Path:
    directory = target
    for part in TASK_DIR.parts:
        directory /= part
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise ValueError(f"Unsafe task directory: {directory}")
        if create:
            directory.mkdir(exist_ok=True)
    return directory


def retire_task(original: bytes | None) -> bytes | None:
    if original is None or (span := block_span(original)) is None:
        return original
    if span[0] == 0 and original[span[1]:] in (b"", b"\n", b"\r\n"):
        return None
    return original[:span[0]] + original[span[1]:]


def atomic_write(path: Path, content: bytes, expected: bytes | None) -> None:
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(content)
        temporary.chmod(mode)
        if read_output(path) != expected:
            raise ValueError(f"{path} changed during synchronization")
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def validate_selection(ref: str | None, modules: list[str] | None) -> None:
    if not isinstance(ref, str) or not RELEASE.fullmatch(ref):
        raise ValueError("Select a release tag with --ref vMAJOR.MINOR.PATCH")
    if not isinstance(modules, list) or not modules or any(
        not isinstance(name, str) or not MODULE.fullmatch(name) for name in modules
    ):
        raise ValueError("Select a nonempty list of valid module names with --modules")
    if len(set(modules)) != len(modules):
        raise ValueError("Select each module only once")


def validate_pin(pin: object) -> None:
    fields = {"ref", "commit", "modules"}
    if (not isinstance(pin, dict) or set(pin) not in (fields, fields | {"layout", "tasks"})
            or not isinstance(pin["commit"], str) or not re.fullmatch(r"[0-9a-f]{40}", pin["commit"])):
        raise ValueError("Invalid pin; expected ref, full commit, and modules")
    validate_selection(pin["ref"], pin["modules"])
    if "layout" in pin:
        tasks = pin["tasks"]
        if (pin["layout"] != "routed" or not isinstance(tasks, list)
                or tasks != [name for name in pin["modules"] if name in tasks]):
            raise ValueError("Invalid routed pin")


def resolve_pin(ref: str | None, modules: list[str] | None, saved: dict) -> dict:
    validate_selection(ref, modules)
    if int(ref[1:].split(".", 1)[0]) >= 3 and modules[0] != BASELINE:
        raise ValueError(f"For v3 and later, select {BASELINE} first in --modules")
    commit = git("rev-parse", "--verify", f"refs/tags/{ref}^{{commit}}").decode().strip()
    if saved.get("ref") == ref and saved.get("commit") != commit:
        raise ValueError("Pinned release tag moved; refusing to replace the recorded commit")
    return {"ref": ref, "commit": commit, "modules": modules}


def encoded_json(value: dict) -> bytes:
    return (json.dumps(value, indent=2) + "\n").encode()


def digest(content: bytes | None) -> str | None:
    return hashlib.sha256(content).hexdigest() if content is not None else None


def plan_outputs(
    target: Path,
    original: bytes | None,
    root: bytes,
    manifest_bytes: bytes | None,
    pin: dict,
    tasks: dict[str, bytes],
    previous: list[str],
    recover: bool,
) -> list[tuple[Path, bytes | None, bytes | None]]:
    """Create tasks before linking them and retire old tasks after unlinking."""
    outputs = []
    for name, task in tasks.items():
        path = task_directory(target) / f"{name}.md"
        old = read_output(path)
        if old and block_span(old) is None:
            raise ValueError(f"Unmanaged task file: {path}. Reconcile local instructions first")
        if old and name not in previous and not recover:
            raise ValueError(f"Task file already exists outside the saved selection: {path}")
        outputs.append((path, old, replace_block(old or b"", task)))
    outputs.append((target / "AGENTS.md", original, root))
    for name in previous:
        if name not in tasks:
            path = task_directory(target) / f"{name}.md"
            old = read_output(path)
            outputs.append((path, old, retire_task(old)))
    # The manifest is last, so a new manifest implies all retirements have finished.
    outputs.append((target / MANIFEST, manifest_bytes, encoded_json(pin)))
    return outputs


def verify_pending(target: Path, expected: dict, hashes: dict, manifest_written: bool) -> None:
    for key in expected.keys() - hashes.keys():
        # A crash after writing the manifest can leave only retired paths unaccounted for.
        if not manifest_written or not re.fullmatch(r"docs/agent-guidance/[a-z][a-z0-9-]*\.md", key):
            raise ValueError(f"Unexpected pending output: {key}")
        content = read_output(task_directory(target) / Path(key).name)
        hashes[key] = [digest(content), digest(content)]
    for key, (old_hash, new_hash) in hashes.items():
        recorded = expected.get(key)
        if (not isinstance(recorded, list) or len(recorded) != 2
                or new_hash != recorded[1] or old_hash not in recorded):
            raise ValueError(f"{key} differs from the pending synchronization; review before recovery")


def sync(
    target: Path,
    ref: str | None = None,
    modules: list[str] | None = None,
    check: bool = False,
    recover: bool = False,
    measure: bool = False,
    max_lines: int | None = None,
    layout: str | None = None,
    max_bytes: int | None = None,
) -> str:
    if not target.is_dir():
        raise ValueError(f"Target directory does not exist: {target}")
    for option, limit in (("--max-lines", max_lines), ("--max-bytes", max_bytes)):
        if limit is not None and (type(limit) is not int or limit < 1):
            raise ValueError(f"{option} must be a positive integer")
    if layout not in (None, "inline", "routed"):
        raise ValueError("Select --layout inline or routed")
    agents_path = target / "AGENTS.md"
    if measure:
        if ref is not None or modules is not None or check or recover or layout is not None:
            raise ValueError("--measure accepts only --target, --max-lines and --max-bytes")
        content = read_output(agents_path)
        if content is None:
            raise ValueError(f"Nothing to measure: {agents_path} does not exist")
        return size_report(content, max_lines, max_bytes)
    manifest_path = target / MANIFEST
    pending_path = target / PENDING
    pending_bytes = read_output(pending_path)
    if pending_bytes is not None and not recover:
        raise ValueError(f"Pending synchronization in {pending_path}; inspect outputs and use --recover")
    if recover and (pending_bytes is None or ref is not None or modules is not None or check
                    or max_lines is not None or max_bytes is not None or layout is not None):
        raise ValueError("--recover requires a pending synchronization and only --target")

    original = read_output(agents_path)
    manifest_bytes = read_output(manifest_path)
    saved = {}
    if manifest_bytes is not None:
        saved = json.loads(manifest_bytes)
        validate_pin(saved)

    if recover:
        pending = json.loads(pending_bytes)
        if (not isinstance(pending, dict) or set(pending) != {"pin", "outputs"}
                or not isinstance(pending["outputs"], dict)):
            raise ValueError(f"Invalid pending synchronization in {pending_path}")
        pin = pending["pin"]
        validate_pin(pin)
        resolve_pin(pin["ref"], pin["modules"], pin)
        layout = pin.get("layout", "inline")
    else:
        pin = resolve_pin(
            ref if ref is not None else saved.get("ref"),
            modules if modules is not None else saved.get("modules"),
            saved,
        )
        layout = layout or saved.get("layout", "inline")
    if layout == "routed" and tuple(map(int, pin["ref"][1:].split("."))) < (4, 5, 0):
        raise ValueError("Routed sync requires v4.5.0 or later; select --layout inline for older pins")
    block, tasks = compose_files(pin["ref"], pin["commit"], pin["modules"], layout)
    if layout == "routed":
        if recover and pin["tasks"] != list(tasks):
            raise ValueError("Pending task selection differs from pinned modules")
        pin.update(layout=layout, tasks=list(tasks))
    if pin["modules"][0] != BASELINE:
        print(f"warning: select {BASELINE} first; other modules assume its Core safeguards",
              file=sys.stderr)
    root = replace_block(original or b"", block)
    report = size_report(root, max_lines, max_bytes)
    outputs = plan_outputs(target, original, root, manifest_bytes, pin, tasks, saved.get("tasks", []), recover)
    changed = [path.relative_to(target).as_posix() for path, old, new in outputs if old != new]
    if check:
        if read_output(pending_path) is not None:
            raise ValueError(f"Synchronization started during check: {pending_path}")
        if changed:
            raise ValueError("Out of sync: " + ", ".join(changed))
        return "Instructions match the pinned release\n" + report
    if not changed and not recover:
        return "Instructions already up to date\n" + report

    hashes = {path.relative_to(target).as_posix(): [digest(old), digest(new)] for path, old, new in outputs}
    if recover:
        verify_pending(target, pending["outputs"], hashes, saved == pin)
    else:
        pending = {"pin": pin, "outputs": hashes}
        try:
            with pending_path.open("xb") as stream:
                stream.write(encoded_json(pending))
        except FileExistsError as error:
            raise ValueError(f"Another synchronization owns {pending_path}") from error
    written = False
    try:
        for path, old, _ in outputs:
            if path.parent != target:
                task_directory(target)
            if read_output(path) != old:
                raise ValueError(f"{path} changed during synchronization")
        for path, old, new in outputs:
            if old != new:
                if path.parent != target:
                    task_directory(target, create=new is not None)
                if new is None:
                    if read_output(path) != old:
                        raise ValueError(f"{path} changed during synchronization")
                    path.unlink()
                else:
                    atomic_write(path, new, old)
                written = True
        for path, _, new in outputs:
            if path.parent != target:
                task_directory(target)
            if read_output(path) != new:
                raise ValueError(f"{path} changed during synchronization; inspect the pending state")
    except (ValueError, OSError):
        if not written and not recover:
            pending_path.unlink()
        raise
    pending_path.unlink()
    return ("Updated " + ", ".join(changed) if changed else "Synchronization recovered") + "\n" + report


def positive_int(value: str) -> int:
    if not value.isascii() or not value.isdigit() or int(value) < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return int(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="Existing consumer directory")
    parser.add_argument("--ref", help="Release tag; defaults to the saved pin")
    parser.add_argument("--modules", nargs="+", help="Module names in composition order; defaults to saved selection")
    parser.add_argument("--layout", choices=("inline", "routed"),
                        help="Save tasks inline (default) or under docs/agent-guidance/ with root read routes")
    parser.add_argument("--check", action="store_true", help="Report drift without writing")
    parser.add_argument("--recover", action="store_true", help="Finish a pending synchronization")
    parser.add_argument("--measure", action="store_true",
                        help="Report AGENTS.md size without a release, manifest, or writes")
    parser.add_argument("--max-lines", type=positive_int, metavar="N",
                        help="Fail when AGENTS.md would exceed N lines; sizes are always reported")
    parser.add_argument("--max-bytes", type=positive_int, metavar="N",
                        help="Report AGENTS.md bytes and fail if the file would exceed N bytes")
    args = parser.parse_args()
    try:
        print(sync(args.target.resolve(), args.ref, args.modules, args.check, args.recover,
                   args.measure, args.max_lines, args.layout, args.max_bytes))
    except (ValueError, OSError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
