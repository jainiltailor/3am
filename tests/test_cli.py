"""The command-line tool and PROMPT.md, which let 3am work without an agent."""

import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "3am.py"


def run(*args, cwd=None):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8")


def project(files):
    folder = Path(tempfile.mkdtemp())
    for name, text in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")
    return folder


def hints(folder, *extra):
    result = run("scan", folder, "--json", *extra)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


class ScanTests(unittest.TestCase):
    def test_finds_each_kind_of_hint(self):
        folder = project({"app/service.py": """
            import requests
            from datetime import datetime

            def pay(order):
                for attempt in range(3):
                    try:
                        return gateway.charge(order.total)
                    except TimeoutError:
                        time.sleep(1)

            def lookup(code):
                return requests.get(f"https://partner.example/{code}")

            def nightly():
                stamp = datetime.now()
                rows = Order.objects.all()
                log = open("export.log", "a")
                price = float(row["price"])
                try:
                    save(rows)
                except Exception:
                    pass
            """})
        found = {h["pattern"] for h in hints(folder)["hints"]}
        self.assertEqual(found, {1, 4, 5, 7, 8, 9, 10, 12})

    def test_quiet_on_safe_code(self):
        folder = project({"app/safe.py": """
            import requests

            def lookup(code):
                return requests.get(f"https://partner.example/{code}", timeout=5)

            def read(path):
                with open(path) as handle:
                    return handle.read()

            def total_pence(rows):
                return sum(row.pence for row in rows)
            """})
        self.assertEqual(hints(folder)["hints"], [])

    def test_points_at_the_line(self):
        folder = project({"jobs/sync.js": "const x = 1;\ntry { go(); } catch (e) {}\n"})
        self.assertEqual(hints(folder)["hints"][0]["where"], "jobs/sync.js:2")

    def test_skips_tests_and_dependencies_unless_asked(self):
        folder = project({"tests/test_app.py": "try:\n    x()\nexcept Exception:\n    pass\n",
                          "node_modules/lib/index.js": "try { a() } catch (e) {}\n"})
        self.assertEqual(hints(folder)["files"], 0)
        self.assertEqual(len(hints(folder, "--include-tests")["hints"]), 1)

    def test_text_report(self):
        folder = project({"app.py": "try:\n    x()\nexcept Exception:\n    pass\n"})
        result = run("scan", folder)
        self.assertIn("1 hint in 1 file", result.stdout)
        self.assertIn("9. Swallowed error", result.stdout)
        self.assertIn("not proven bugs", result.stdout)

    def test_scan_needs_a_folder(self):
        self.assertEqual(run("scan", ROOT / "missing-folder").returncode, 1)


class OtherCommandTests(unittest.TestCase):
    def test_patterns_lists_all_twelve(self):
        patterns = json.loads(run("patterns", "--json").stdout)
        self.assertEqual([p["number"] for p in patterns], list(range(1, 13)))
        self.assertTrue(all(p["at_3am"] and p["spot_it"] for p in patterns))

    def test_new_then_card(self):
        folder = Path(tempfile.mkdtemp())
        self.assertEqual(run("new", cwd=folder).returncode, 0)
        result = run("card", cwd=folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((folder / "3am-report" / "incident.svg").exists())
        self.assertEqual(run("new", cwd=folder).returncode, 1)

    def test_card_from_the_example(self):
        output = Path(tempfile.mkdtemp()) / "card.svg"
        result = run("card", ROOT / "docs" / "example-incident.json", "-o", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(output.read_text(encoding="utf-8").startswith("<svg"))

    def test_prompt(self):
        self.assertIn("3am: instructions for any AI chat", run("prompt").stdout)


class PromptTests(unittest.TestCase):
    def test_prompt_is_up_to_date(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "build_prompt.py"),
                                 "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_prompt_holds_the_skill_and_every_reference(self):
        prompt = (ROOT / "PROMPT.md").read_text(encoding="utf-8")
        self.assertIn("## Step 4: Prove it", prompt)
        self.assertIn("NOT PROVEN** until they run it", prompt)
        for reference in (ROOT / "skills" / "3am" / "references").glob("*.md"):
            self.assertIn(f"`references/{reference.name}`", prompt)


if __name__ == "__main__":
    unittest.main()
