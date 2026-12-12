"""Check the skill folder is complete and its SKILL.md is valid."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "3am"
SKILL_MD = (SKILL / "SKILL.md").read_text(encoding="utf-8")


def frontmatter():
    match = re.match(r"^---\n(.*?)\n---\n", SKILL_MD, re.S)
    if not match:
        raise AssertionError("SKILL.md must start with a --- frontmatter block")
    fields = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class SkillTests(unittest.TestCase):
    def test_name_matches_folder(self):
        name = frontmatter().get("name")
        self.assertEqual(name, SKILL.name)
        self.assertRegex(name, r"^[a-z0-9-]{1,64}$")

    def test_description_is_present_and_not_too_long(self):
        description = frontmatter().get("description", "")
        self.assertGreater(len(description), 50)
        self.assertLessEqual(len(description), 1024)

    def test_every_referenced_file_exists(self):
        paths = set(re.findall(r"`((?:references|scripts)/[\w./-]+)`", SKILL_MD))
        paths |= set(re.findall(r"/((?:references|scripts)/[\w.-]+\.\w+)", SKILL_MD))
        self.assertTrue(paths, "SKILL.md should point to its reference files")
        for path in sorted(paths):
            with self.subTest(path=path):
                self.assertTrue((SKILL / path).is_file(), f"{path} is missing")

    def test_steps_are_numbered_in_order(self):
        steps = [int(n) for n in re.findall(r"^## Step (\d+):", SKILL_MD, re.M)]
        self.assertEqual(steps, list(range(1, len(steps) + 1)))

    def test_failure_catalogue_has_twelve_patterns(self):
        catalogue = (SKILL / "references" / "failure-patterns.md").read_text(encoding="utf-8")
        headings = re.findall(r"^## (\d+)\. ", catalogue, re.M)
        self.assertEqual([int(h) for h in headings], list(range(1, 13)))


if __name__ == "__main__":
    unittest.main()
