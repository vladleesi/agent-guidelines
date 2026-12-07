#!/usr/bin/env python3
"""Compose release-pinned modules into AGENTS.md using only the standard library."""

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
        raise ValueError("AGENTS.md must have one matching pair of managed markers")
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


def size_report(content: bytes, max_lines: int | None) -> str:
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
    return report


def compose(ref: str, commit: str, modules: list[str]) -> bytes:
    parts = [
        START.decode(),
        "# Shared coding guidelines",
        f"Source: vladleesi/agent-guidelines {ref} ({commit}).",
        "Generated section: update with scripts/sync.py; keep local rules outside it.",
        "Apply these guidelines to relevant work in this directory and its descendants.",
        "Explicit project-specific rules outside this section and more specific",
        "directory instructions take precedence over these shared defaults.",
    ]
    for name in modules:
        if not isinstance(name, str) or not MODULE.fullmatch(name):
            raise ValueError(f"Invalid module name: {name!r}")
        if not git("ls-tree", "--name-only", commit, "--", f"modules/{name}.md").strip():
            hint = f"; select {REMOVED[name]} instead" if name in REMOVED else ""
            raise ValueError(f"Module {name!r} is not in the selected release{hint}")
        content = git("show", f"{commit}:modules/{name}.md").decode("utf-8").strip()
        if not content.startswith("# ") or START.decode() in content or END.decode() in content:
            raise ValueError(f"Invalid module content: {name}")
        parts.extend(["", content])
    parts.extend(["", END.decode()])
    return "\n".join(parts).encode("utf-8")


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
    if (not isinstance(pin, dict) or set(pin) != {"ref", "commit", "modules"}
            or not isinstance(pin["commit"], str) or not re.fullmatch(r"[0-9a-f]{40}", pin["commit"])):
        raise ValueError("Invalid pin; expected ref, full commit, and modules")
    validate_selection(pin["ref"], pin["modules"])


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


def sync(
    target: Path,
    ref: str | None = None,
    modules: list[str] | None = None,
    check: bool = False,
    recover: bool = False,
    measure: bool = False,
    max_lines: int | None = None,
) -> str:
    if not target.is_dir():
        raise ValueError(f"Target directory does not exist: {target}")
    if max_lines is not None and (isinstance(max_lines, bool) or not isinstance(max_lines, int)
                                  or max_lines < 1):
        raise ValueError("--max-lines must be a positive integer")
    agents_path = target / "AGENTS.md"
    if measure:
        if ref is not None or modules is not None or check or recover:
            raise ValueError("--measure accepts only --target and --max-lines")
        content = read_output(agents_path)
        if content is None:
            raise ValueError(f"Nothing to measure: {agents_path} does not exist")
        return size_report(content, max_lines)
    manifest_path = target / MANIFEST
    pending_path = target / PENDING
    pending_bytes = read_output(pending_path)
    if pending_bytes is not None and not recover:
        raise ValueError(f"Pending synchronization in {pending_path}; inspect both files and use --recover")
    if recover and (pending_bytes is None or ref is not None or modules is not None or check
                    or max_lines is not None):
        raise ValueError("--recover requires a pending synchronization and no ref, modules, check, or max-lines")

    original = read_output(agents_path)
    manifest_bytes = read_output(manifest_path)
    saved = {}
    if manifest_bytes is not None:
        saved = json.loads(manifest_bytes)
        validate_pin(saved)

    if recover:
        pending = json.loads(pending_bytes)
        if not isinstance(pending, dict) or set(pending) != {"pin", "outputs"}:
            raise ValueError(f"Invalid pending synchronization in {pending_path}")
        pin = pending["pin"]
        validate_pin(pin)
        resolve_pin(pin["ref"], pin["modules"], pin)
    else:
        pin = resolve_pin(
            ref if ref is not None else saved.get("ref"),
            modules if modules is not None else saved.get("modules"),
            saved,
        )
    block = compose(pin["ref"], pin["commit"], pin["modules"])
    if pin["modules"][0] != BASELINE:
        print(f"warning: select {BASELINE} first; other modules assume its Core safeguards",
              file=sys.stderr)
    outputs = [
        (agents_path, original, replace_block(original or b"", block)),
        (manifest_path, manifest_bytes, encoded_json(pin)),
    ]
    changed = [path.name for path, old, new in outputs if old != new]
    if check:
        if read_output(pending_path) is not None:
            raise ValueError(f"Synchronization started during check: {pending_path}")
        if changed:
            raise ValueError("Out of sync: " + ", ".join(changed))
        return "Instructions match the pinned release\n" + size_report(outputs[0][2], max_lines)
    report = size_report(outputs[0][2], max_lines)
    if not changed and not recover:
        return "Instructions already up to date\n" + report

    if recover:
        expected = pending["outputs"]
        for path, old, new in outputs:
            recorded = expected.get(path.name) if isinstance(expected, dict) else None
            if (not isinstance(recorded, list) or len(recorded) != 2
                    or digest(new) != recorded[1] or digest(old) not in recorded):
                raise ValueError(f"{path} differs from the pending synchronization; review before recovery")
    else:
        pending = {"pin": pin, "outputs": {path.name: [digest(old), digest(new)] for path, old, new in outputs}}
        try:
            with pending_path.open("xb") as stream:
                stream.write(encoded_json(pending))
        except FileExistsError as error:
            raise ValueError(f"Another synchronization owns {pending_path}") from error
    written = False
    try:
        for path, old, _ in outputs:
            if read_output(path) != old:
                raise ValueError(f"{path} changed during synchronization")
        for path, old, new in outputs:
            if old != new:
                atomic_write(path, new, old)
                written = True
        for path, _, new in outputs:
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
    parser.add_argument("--check", action="store_true", help="Report drift without writing")
    parser.add_argument("--recover", action="store_true", help="Finish a pending synchronization")
    parser.add_argument("--measure", action="store_true",
                        help="Report AGENTS.md size without a release, manifest, or writes")
    parser.add_argument("--max-lines", type=positive_int, metavar="N",
                        help="Fail when AGENTS.md would exceed N lines; sizes are always reported")
    args = parser.parse_args()
    try:
        print(sync(args.target.resolve(), args.ref, args.modules, args.check, args.recover,
                   args.measure, args.max_lines))
    except (ValueError, OSError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
