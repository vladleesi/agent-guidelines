"""Check that the linter table in docs/enforcement.md matches the modules, offline."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SECTION = "### Linter rules for task guidance"
COLUMNS = ["Module", "Bullet", "Tool", "Rule", "Coverage"]


def squash(text):
    """Collapse whitespace, so a bullet wrapped across lines still matches."""
    return " ".join(text.split())


def table_rows(enforcement):
    """The linter table's data rows, each as a list of cell texts."""
    section = enforcement.split(SECTION, 1)
    if len(section) != 2:
        return None, ["missing section: " + SECTION]
    lines = []
    for line in section[1].splitlines()[1:]:
        if line.startswith("#"):
            break
        if line.startswith("|"):
            lines.append([cell.strip() for cell in line.strip().strip("|").split(" | ")])
    if len(lines) < 3:
        return None, ["the linter table has no rows"]
    if lines[0] != COLUMNS:
        return None, [f"columns must be {COLUMNS}, not {lines[0]}"]
    return lines[2:], []


def check(enforcement, modules):
    """Problems in the linter table: an empty list means it matches `modules`.

    `modules` maps a module name such as "kotlin" to its text.
    """
    rows, errors = table_rows(enforcement)
    if rows is None:
        return errors
    tools = set()
    for number, row in enumerate(rows, 1):
        where = f"row {number}"
        if len(row) != len(COLUMNS):
            errors.append(f"{where}: expected {len(COLUMNS)} cells, found {len(row)}")
            continue
        module, bullet, tool, rule, coverage = row
        name = module.strip("`")
        tools.update(part.strip() for part in tool.split(",") if part.strip())
        if name not in modules:
            errors.append(f"{where}: unknown module {module}")
        elif not (len(bullet) > 2 and bullet.startswith('"') and bullet.endswith('"')):
            errors.append(f"{where}: the bullet must be quoted: {bullet}")
        elif squash(bullet[1:-1]) not in squash(modules[name]):
            errors.append(f"{where}: bullet not in {name}: {bullet}")
        if not tool or not rule:
            errors.append(f"{where}: the tool and the rule are required")
        if not (coverage.startswith("Full") or re.match(r"Partial: \S", coverage)):
            errors.append(f"{where}: coverage must start with Full or 'Partial: ' and what is left: {coverage}")
    for name, text in sorted(modules.items()):
        for tool in sorted(tools):
            if re.search(rf"(?<![\w-]){re.escape(tool)}(?![\w-])", text, re.IGNORECASE):
                errors.append(f"module {name} names the tool {tool}")
    return errors


def real_modules():
    return {path.stem: path.read_text(encoding="utf-8") for path in (ROOT / "modules").glob("*.md")}


class EnforcementTableTest(unittest.TestCase):
    def setUp(self):
        self.enforcement = (ROOT / "docs/enforcement.md").read_text(encoding="utf-8")
        self.modules = real_modules()

    def test_the_real_docs_pass(self):
        self.assertEqual([], check(self.enforcement, self.modules))

    def test_a_module_that_names_a_listed_tool_fails(self):
        self.modules["general"] += "\n- Run ruff before every commit.\n"
        errors = check(self.enforcement, self.modules)
        self.assertIn("module general names the tool ruff", errors)

    def test_a_bullet_missing_from_its_module_fails(self):
        self.modules["kotlin"] = self.modules["kotlin"].replace("inject dispatchers", "pass dispatchers")
        errors = check(self.enforcement, self.modules)
        self.assertEqual(1, len([error for error in errors if "bullet not in kotlin" in error]), errors)

    def test_an_unknown_module_fails(self):
        changed = self.enforcement.replace("| `python` | \"Catch", "| `perl` | \"Catch", 1)
        self.assertNotEqual(changed, self.enforcement)
        errors = check(changed, self.modules)
        self.assertEqual(["row 7: unknown module `perl`"], errors)

    def test_coverage_that_is_neither_full_nor_partial_with_a_reason_fails(self):
        for coverage in ("Some", "Partial", "Partial:", "partial: files only"):
            changed = self.enforcement.replace("| Partial: view models only. |", f"| {coverage} |", 1)
            self.assertNotEqual(changed, self.enforcement)
            errors = check(changed, self.modules)
            self.assertEqual(1, len([error for error in errors if "coverage must start" in error]), (coverage, errors))

    def test_a_missing_section_fails(self):
        self.assertEqual(["missing section: " + SECTION], check("# Enforcement\n", self.modules))


if __name__ == "__main__":
    unittest.main()
