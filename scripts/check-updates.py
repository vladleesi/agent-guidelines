#!/usr/bin/env python3
"""Suggest an agent-guidelines release from the consumer repo. Never install it."""

import argparse
from datetime import date, datetime, timezone
from http.client import HTTPException, HTTPSConnection
import json
import re
import subprocess


REPO = "vladleesi/agent-guidelines"
TAG = re.compile(r"v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", re.ASCII)


def version(tag: str) -> tuple[int, ...]:
    match = TAG.fullmatch(tag) if isinstance(tag, str) else None
    if not match:
        raise ValueError("Expected vMAJOR.MINOR.PATCH")
    return tuple(map(int, match.groups()))


def config(key: str, *values: str) -> str | None:
    read = not values
    args = ["git", "config", "--local", "--no-includes"]
    if read:
        args.extend(["--null", "--get-all"])
    result = subprocess.run([*args, "agentGuidelines." + key, *values], capture_output=True)
    if read and result.returncode == 1 and not result.stderr:
        return None
    result.check_returncode()
    if read:
        if result.stdout.count(b"\0") != 1:
            raise ValueError("Ambiguous update settings")
        return result.stdout[:-1].decode()
    return None


def latest_release() -> str:
    connection = HTTPSConnection("api.github.com", timeout=5)
    try:
        connection.request("GET", f"/repos/{REPO}/releases/latest",
                           headers={"User-Agent": "agent-guidelines"})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError("No release available")
        metadata = json.loads(response.read(1024 * 1024))
        if not isinstance(metadata, dict) or metadata.get("draft") is not False or metadata.get("prerelease") is not False:
            raise ValueError("Expected a stable release")
        return metadata.get("tag_name")
    finally:
        connection.close()


def suggestion(current: str, today: date) -> str | None:
    try:
        pin = version(current)
        if config("updates") not in (None, "on"):
            return None
        last = config("lastCheck")
        if last is not None:
            checked = date.fromisoformat(last)
            if checked.isoformat() != last or (today - checked).days < 30:
                return None
        offered = config("lastOffered")
        threshold = pin if offered is None else max(pin, version(offered))
        config("lastCheck", today.isoformat())
        latest = latest_release()
        if version(latest) > threshold:
            config("lastOffered", latest)
            return f"{current} → {latest} https://github.com/{REPO}/releases/tag/{latest}"
    except (ValueError, OSError, HTTPException, subprocess.CalledProcessError, RecursionError):
        # An optional check must not interrupt the user's work.
        return None
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current", required=True, help="Installed agent-guidelines tag")
    args = parser.parse_args()
    if message := suggestion(args.current, datetime.now(timezone.utc).date()):
        print(message)
