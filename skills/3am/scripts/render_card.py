#!/usr/bin/env python3
"""Draw a 3am incident card as SVG.

Usage:
    python render_card.py 3am-report/incident.json -o 3am-report/incident.svg

Needs Python 3.8 or newer. No other packages.
"""

import argparse
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

WIDTH, HEIGHT = 1200, 630
SANS = "'Inter', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'Courier New', monospace"

NIGHT = "#0F1226"
PANEL = "#181C3A"
TEXT = "#F3F1FF"
MUTED = "#A9A6CC"
ALARM = "#FF5A5F"
PROVEN = "#3DDC97"
UNPROVEN = "#FFB547"

BADGES = {
    "PROVEN": ("Proven by a test", PROVEN),
    "NOT PROVEN": ("Not proven", UNPROVEN),
    "FIXED": ("Fixed and verified", PROVEN),
}

REQUIRED = ("title", "where", "pattern", "likelihood", "impact", "evidence", "story", "fix")


class CardError(Exception):
    """The incident file cannot be drawn."""


def text_width(text, size, mono=False):
    """Estimate a line's width in pixels. Generous, because fonts vary."""
    if mono:
        return len(text) * size * 0.62
    total = 0.0
    for letter in text:
        if letter in "WM@%" or ord(letter) > 0x2E7F:
            total += 0.95
        elif letter.isupper() or letter.isdigit():
            total += 0.66
        elif letter in "il.,;:'!| ":
            total += 0.3
        else:
            total += 0.54
    return total * size


def wrap(text, size, max_width, max_lines, field, mono=False):
    """Split text into lines that fit, or explain what to shorten."""
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and text_width(candidate, size, mono) > max_width:
            lines.append(line)
            line = word
        else:
            line = candidate
        if text_width(line, size, mono) > max_width:
            raise CardError(f"A word in '{field}' is too long to fit: {word[:40]}")
    if line:
        lines.append(line)
    if len(lines) > max_lines:
        raise CardError(f"'{field}' needs {len(lines)} lines but only {max_lines} fit. Shorten it.")
    return lines


def load_incident(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as error:
        raise CardError(f"Cannot read {path}: {error}")
    except json.JSONDecodeError as error:
        raise CardError(f"{path} is not valid JSON (line {error.lineno}): {error.msg}")
    if not isinstance(data, dict):
        raise CardError("The incident file must be a JSON object.")

    missing = [key for key in REQUIRED if key not in data]
    if missing:
        raise CardError(f"Missing fields: {', '.join(missing)}")
    for key in ("likelihood", "impact"):
        if data[key] not in (1, 2, 3):
            raise CardError(f"'{key}' must be 1, 2 or 3.")
    if data["evidence"] not in BADGES:
        raise CardError("'evidence' must be PROVEN, NOT PROVEN or FIXED.")
    for key in ("title", "where", "pattern", "story", "fix", "time"):
        if key in data and not isinstance(data[key], str):
            raise CardError(f"'{key}' must be text.")
    return data


def text(x, y, content, size, fill, weight=400, family=SANS, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(content)}</text>'
    )


def render_card(incident):
    """Return a complete SVG document for an incident."""
    time = incident.get("time", "03:07")
    badge_label, badge_colour = BADGES[incident["evidence"]]
    score = incident["likelihood"] * incident["impact"]

    title_lines = wrap(incident["title"], 46, 1000, 2, "title")
    story_lines = wrap(incident["story"], 24, 1060, 3, "story")
    fix_lines = wrap(incident["fix"], 22, 940, 1, "fix")
    where_lines = wrap(incident["where"], 20, 560, 1, "where", mono=True)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img">',
        f"<title>{escape(incident['title'])}</title>",
        f"<desc>{escape(incident['story'])}</desc>",
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{NIGHT}"/>',
        f'<rect x="0" y="0" width="{WIDTH}" height="10" fill="{ALARM}"/>',
        # Alarm clock row
        f'<circle cx="78" cy="82" r="11" fill="{ALARM}"/>',
        f'<circle cx="78" cy="82" r="20" fill="none" stroke="{ALARM}" stroke-opacity="0.35" stroke-width="3"/>',
        text(112, 99, time, 52, TEXT, 800, MONO),
        text(286, 96, "Simulated incident", 24, MUTED, 500),
        f'<rect x="{WIDTH - 330}" y="58" width="270" height="48" rx="24" fill="none" '
        f'stroke="{badge_colour}" stroke-width="3"/>',
        f'<circle cx="{WIDTH - 298}" cy="82" r="8" fill="{badge_colour}"/>',
        text(WIDTH - 280, 90, badge_label, 22, badge_colour, 700),
    ]

    y = 190
    for line in title_lines:
        parts.append(text(70, y, line, 46, TEXT, 800))
        y += 56

    y += 6
    for line in story_lines:
        parts.append(text(70, y, line, 24, MUTED))
        y += 34

    # Facts panel
    panel_y = 430
    parts += [
        f'<rect x="60" y="{panel_y}" width="{WIDTH - 120}" height="120" rx="16" fill="{PANEL}"/>',
        text(90, panel_y + 40, "Where", 18, MUTED, 600),
        text(90, panel_y + 72, where_lines[0], 20, TEXT, 500, MONO),
        text(690, panel_y + 40, "Pattern", 18, MUTED, 600),
        text(690, panel_y + 72, incident["pattern"][:34], 20, TEXT, 600),
        text(1000, panel_y + 40, "Risk", 18, MUTED, 600),
        text(1000, panel_y + 76, f"{score}/9", 30, ALARM if score >= 6 else UNPROVEN, 800),
        text(90, panel_y + 104, f"Fix: {fix_lines[0]}", 18, PROVEN, 600),
    ]

    parts += [
        text(70, HEIGHT - 34, "Found before it happened by 3am", 20, MUTED, 600),
        text(WIDTH - 70, HEIGHT - 34, "github.com/jainiltailor/3am", 20, MUTED, 500, MONO, "end"),
        "</svg>",
        "",
    ]
    return "\n".join(parts)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Draw a 3am incident card as SVG.")
    parser.add_argument("incident", help="path to the incident JSON file")
    parser.add_argument("-o", "--output", default="3am-report/incident.svg", help="SVG file to write")
    args = parser.parse_args(argv)

    try:
        svg = render_card(load_incident(args.incident))
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(svg.encode("utf-8"))
    except (CardError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
