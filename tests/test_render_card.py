import json
import sys
import tempfile
import unittest
import xml.dom.minidom
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "3am" / "scripts"))

from render_card import CardError, load_incident, main, render_card  # noqa: E402

EXAMPLE = json.loads((ROOT / "docs" / "example-incident.json").read_text(encoding="utf-8"))


def incident(**changes):
    data = dict(EXAMPLE)
    data.update(changes)
    return data


class RenderCardTests(unittest.TestCase):
    def test_example_renders_valid_svg(self):
        svg = render_card(EXAMPLE)
        xml.dom.minidom.parseString(svg)
        self.assertIn("Proven by a test", svg)
        self.assertIn("6/9", svg)

    def test_each_evidence_label_has_a_badge(self):
        for evidence, label in [
            ("PROVEN", "Proven by a test"),
            ("NOT PROVEN", "Not proven"),
            ("FIXED", "Fixed and verified"),
        ]:
            with self.subTest(evidence=evidence):
                self.assertIn(label, render_card(incident(evidence=evidence)))

    def test_special_characters_are_escaped(self):
        svg = render_card(incident(title='<script>alert("x")</script> & more'))
        xml.dom.minidom.parseString(svg)
        self.assertNotIn("<script>", svg)

    def test_story_that_is_too_long_is_rejected(self):
        with self.assertRaisesRegex(CardError, "story"):
            render_card(incident(story="word " * 200))

    def test_unbroken_long_word_is_rejected(self):
        with self.assertRaisesRegex(CardError, "too long"):
            render_card(incident(title="x" * 200))


class LoadIncidentTests(unittest.TestCase):
    def load(self, content):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "incident.json"
            path.write_text(content, encoding="utf-8")
            return load_incident(path)

    def test_valid_file_loads(self):
        self.assertEqual(self.load(json.dumps(EXAMPLE))["likelihood"], 2)

    def test_missing_field_is_named(self):
        data = dict(EXAMPLE)
        del data["fix"]
        with self.assertRaisesRegex(CardError, "fix"):
            self.load(json.dumps(data))

    def test_score_out_of_range_is_rejected(self):
        with self.assertRaisesRegex(CardError, "likelihood"):
            self.load(json.dumps(incident(likelihood=5)))

    def test_unknown_evidence_is_rejected(self):
        with self.assertRaisesRegex(CardError, "evidence"):
            self.load(json.dumps(incident(evidence="MAYBE")))

    def test_invalid_json_gives_line_number(self):
        with self.assertRaisesRegex(CardError, "line 1"):
            self.load("{not json")


class CommandLineTests(unittest.TestCase):
    def test_writes_svg_and_returns_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "report" / "card.svg"
            code = main([str(ROOT / "docs" / "example-incident.json"), "-o", str(output)])
            self.assertEqual(code, 0)
            xml.dom.minidom.parse(str(output))

    def test_missing_file_returns_one(self):
        with tempfile.TemporaryDirectory() as folder:
            code = main([str(Path(folder) / "nope.json"), "-o", str(Path(folder) / "x.svg")])
            self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
