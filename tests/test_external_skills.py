"""Check docs/external-skills.md against the modules and the synchronizer, offline."""

import importlib.util
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/external-skills.md"
COMMIT = re.compile(r"[0-9a-f]{40}")
ROUTE_COLUMNS = "| Work | Skill | Source and pin |"

spec = importlib.util.spec_from_file_location("guideline_sync", ROOT / "scripts/sync.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def section(text, heading):
    """The text under a `##` heading, up to the next one outside a code fence."""
    lines = []
    fence = False
    for line in text.split(f"\n## {heading}\n", 1)[1].splitlines():
        fence ^= line.startswith("```")
        if line.startswith("## ") and not fence:
            break
        lines.append(line)
    return "\n".join(lines)


def rows(table):
    """Data rows of the first Markdown table in `table`, as lists of cells."""
    lines = [line for line in table.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.strip("|").split(" | ")] for line in lines[2:]]


def fenced(text, language):
    return re.findall(rf"```{language}\n(.*?)\n```", text, flags=re.S)


def check(doc, modules):
    """Problems in the catalog: an empty list means it keeps its promises.

    `modules` maps a module name such as "kotlin" to its text.
    """
    errors = []
    catalog = section(doc, "Sources evaluated").split("\n### ", 1)[0]
    sources = rows(catalog)
    if not sources:
        errors.append("the source table has no rows")
    names = set()
    for row in sources:
        slug = re.search(r"\[([\w.-]+/[\w.-]+)\]\(https://github\.com/\1\)", row[0])
        if slug is None:
            errors.append(f"source must link its GitHub repository: {row[0]}")
            continue
        names.add(slug[1])
        if COMMIT.fullmatch(row[1].strip("`")) is None:
            errors.append(f"{slug[1]}: the evaluated commit must be a full SHA: {row[1]}")
    picks = section(doc, "Sources evaluated").split("### Pick by project", 1)[1].split("\n### ", 1)[0]
    presets = {row[1].strip("`") for row in rows(picks)}
    for row in rows(picks):
        names.update(set(re.findall(r"`([a-z0-9-]+)`", row[2])) - presets)
    names.update(re.findall(r"https://([\w.-]+)/mcp", section(doc, "MCP servers")))
    for module, text in sorted(modules.items()):
        for name in sorted(names):
            if re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text, re.IGNORECASE):
                errors.append(f"module {module} names {name}")
    for block in fenced(doc, "sh"):
        if "@latest" in block or re.search(r"--all\b", block):
            errors.append(f"a command floats or installs everything: {block.splitlines()[0]}")
        for pin in re.findall(r"(?:--pin (?:[\w.-]+/[\w.-]+=)?|skill_commit=)(\S+)", block):
            if COMMIT.fullmatch(pin) is None:
                errors.append(f"a command pins something other than a full SHA: {pin}")
    blocks = fenced(section(doc, "Route and record"), "markdown")
    if len(blocks) != 1 or ROUTE_COLUMNS not in blocks[0]:
        errors.append("the route block needs one table with columns " + ROUTE_COLUMNS)
    else:
        for row in rows(blocks[0]):
            if COMMIT.search(row[-1]) is None:
                errors.append(f"a route records no full SHA: {row[1]}")
    return errors


def check_catalog(doc, catalog):
    """Differences between the page and the installer's catalog."""
    errors = []
    listed = {}
    for row in rows(section(doc, "Sources evaluated").split("\n### ", 1)[0]):
        listed[re.search(r"\[([^\]]+)\]", row[0])[1]] = row[1].strip("`")
    recorded = {source: data["commit"] for source, data in catalog["sources"].items()}
    if listed != recorded:
        errors.append(f"sources or commits differ: page {listed}, catalog {recorded}")
    picks = section(doc, "Sources evaluated").split("### Pick by project", 1)[1].split("\n### ", 1)[0]
    presets = {}
    for row in rows(picks):
        if row[1] != "None":
            presets[row[1].strip("`")] = set(re.findall(r"`([a-z0-9-]+)`", row[2]))
    for name, members in catalog["presets"].items():
        own = presets.get(name, set()) - set(catalog["presets"])
        for nested in presets.get(name, set()) & set(catalog["presets"]):
            own |= set(catalog["presets"][nested])
        if own != set(members):
            errors.append(f"preset {name} differs: page {sorted(own)}, catalog {sorted(members)}")
    if set(presets) != set(catalog["presets"]):
        errors.append(f"presets differ: page {sorted(presets)}, catalog {sorted(catalog['presets'])}")
    return errors


def real_modules():
    return {path.stem: path.read_text(encoding="utf-8") for path in (ROOT / "modules").glob("*.md")}


class ExternalSkillsTest(unittest.TestCase):
    def setUp(self):
        self.doc = DOC.read_text(encoding="utf-8")
        self.modules = real_modules()

    def test_the_real_docs_pass(self):
        self.assertEqual([], check(self.doc, self.modules))

    def test_the_page_matches_the_installer_catalog(self):
        catalog = json.loads((ROOT / "scripts/external-skills.json").read_text(encoding="utf-8"))
        self.assertEqual([], check_catalog(self.doc, catalog))
        catalog["sources"]["android/skills"]["commit"] = "0" * 40
        catalog["presets"]["web"].append("promql")
        errors = check_catalog(self.doc, catalog)
        self.assertEqual(2, len(errors), errors)

    def test_a_module_that_names_a_source_or_skill_fails(self):
        self.modules["kotlin"] += "\n- Use r8-analyzer from android/skills.\n"
        errors = check(self.doc, self.modules)
        self.assertIn("module kotlin names android/skills", errors)
        self.assertIn("module kotlin names r8-analyzer", errors)

    def test_a_short_or_moving_pin_fails(self):
        full = "c3391a1fd07434c7d4e4b34838cbca26e5f569d0"
        self.assertIn(full, self.doc)
        for moving in ("c3391a1", "main", "v1.0.29"):
            with self.subTest(pin=moving):
                errors = check(self.doc.replace(full, moving), self.modules)
                self.assertTrue(any("full SHA" in error for error in errors), errors)

    def test_a_floating_command_fails(self):
        changed = self.doc.replace("npm view modern-web-guidance version", "npx modern-web-guidance@latest search", 1)
        self.assertNotEqual(changed, self.doc)
        self.assertTrue(any("floats" in error for error in check(changed, self.modules)))

    def test_sync_leaves_the_route_block_and_skill_folders_alone(self):
        self.assertNotRegex((ROOT / "scripts/sync.py").read_text(encoding="utf-8"), r"skills")
        block = fenced(section(self.doc, "Route and record"), "markdown")[0].encode() + b"\n"
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            source, target = base / "source", base / "project"
            source.mkdir()
            target.mkdir()
            for name in ("agent-workflow", "frontend"):
                (source / "modules").mkdir(exist_ok=True)
                (source / "modules" / f"{name}.md").write_bytes((ROOT / "modules" / f"{name}.md").read_bytes())
            git = ["git", "-C", str(source), "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                   "-c", "commit.gpgsign=false"]
            for command in (["init", "--quiet"], ["add", "."], ["commit", "--quiet", "-m", "Fixture"], ["tag", "v4.0.0"]):
                subprocess.run(git + command, check=True, capture_output=True)
            skill = target / ".agents/skills/example/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_bytes(b"---\nname: example\n---\nPinned text.\n")
            (target / "AGENTS.md").write_bytes(block)
            with patch.object(sync, "SOURCE", source):
                sync.sync(target, ref="v4.0.0", modules=["agent-workflow", "frontend"])
                sync.sync(target, check=True)
            self.assertTrue((target / "AGENTS.md").read_bytes().startswith(block))
            self.assertEqual(b"---\nname: example\n---\nPinned text.\n", skill.read_bytes())
            self.assertEqual({"example"}, {path.name for path in (target / ".agents/skills").iterdir()})


if __name__ == "__main__":
    unittest.main()
