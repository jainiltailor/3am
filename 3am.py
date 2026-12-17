#!/usr/bin/env python3
"""3am from the command line. No AI needed.

    python 3am.py scan [folder]           list places worth checking, by pattern
    python 3am.py patterns                print the 12 failure patterns as a checklist
    python 3am.py new                     start 3am-report/incident.json from a template
    python 3am.py card [incident.json]    draw the incident card as an SVG
    python 3am.py prompt [-o prompt.md]   the skill as one prompt, for any AI chat

`scan` only reads files. It never runs your code and never sends anything anywhere.
Its results are hints to check by hand, not proven bugs: proving one is what the
3am skill does with an AI agent.

Needs Python 3.9 or newer. Nothing to install.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills" / "3am"
PATTERNS_FILE = SKILL / "references" / "failure-patterns.md"
PROMPT = ROOT / "PROMPT.md"
sys.path.insert(0, str(SKILL / "scripts"))

SOURCE = {".py", ".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx", ".cs", ".java", ".kt",
          ".go", ".rb", ".php", ".sql"}
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "env", "dist", "build", "target",
             "bin", "obj", "__pycache__", "vendor", ".tox", ".idea", ".vscode", "3am-report"}
MAX_BYTES = 1_000_000
PER_PATTERN = 20

RETRY = re.compile(r"retr(y|ies)|attempt|backoff|while\s+true|for\s+_\s+in\s+range", re.I)
SIDE_EFFECT = re.compile(r"\b(charge|pay|refund|transfer|capture|send\w*|publish|notify|"
                         r"create_order|place_order|email)\w*\s*\(", re.I)
HTTP_CALL = re.compile(r"\b(requests|httpx)\.(get|post|put|patch|delete|request|head)\s*\(|"
                       r"\burlopen\s*\(")
EXCEPT_LINE = re.compile(r"^\s*except(\s+[\w.]+(\s+as\s+\w+)?)?\s*:\s*(#.*)?$")
EMPTY_CATCH = re.compile(r"\bcatch\s*(\([^)]*\))?\s*\{\s*\}")
OPEN_ASSIGN = re.compile(r"^\s*\w+\s*=\s*open\s*\(")
MONEY_WORD = re.compile(r"price|amount|total|cost|balance|pence|cents|money|fee|refund", re.I)
FLOAT_USE = re.compile(r"\bfloat\s*\(|\b(float|double)\s+\w+|:\s*float\b")
SELECT_ALL = re.compile(r"\bselect\s+\*\s+from\b", re.I)
BOUNDED = re.compile(r"\b(limit|top|fetch\s+first|offset)\b", re.I)
ORM_ALL = re.compile(r"\.(objects\.all|all)\s*\(\s*\)")
NAIVE_TIME = re.compile(r"\bdatetime\.(utcnow|now)\s*\(\s*\)|\bDateTime\.Now\b")
FIXED_SLEEP = re.compile(r"\b(time\.sleep|Thread\.Sleep|setTimeout|Task\.Delay)\s*\(\s*\d")

PATTERN_NAMES = {
    1: "Retry without idempotency",
    4: "Outbound call with no timeout",
    5: "Retry storm",
    7: "Unbounded query",
    8: "Time bomb",
    9: "Swallowed error",
    10: "Resource leak",
    12: "Money and precision errors",
}


def nearby(lines, index, before, after=0):
    return "\n".join(lines[max(0, index - before):index + after + 1])


def hints_for_file(lines):
    """Yield (pattern number, line number, message) for one file's lines."""
    for i, line in enumerate(lines):
        code = line.strip()
        if not code or code.startswith(("#", "//", "*", "--")):
            continue
        if SIDE_EFFECT.search(line) and not re.match(r"\s*(def|function|async def)\b", line) \
                and RETRY.search(nearby(lines, i, 8)):
            yield 1, i + 1, "Changes something outside the app inside a retry. Safe to run twice?"
        if HTTP_CALL.search(line) and "timeout" not in nearby(lines, i, 0, 3):
            yield 4, i + 1, "Outbound call with no timeout set."
        if FIXED_SLEEP.search(line) and RETRY.search(nearby(lines, i, 6)):
            yield 5, i + 1, "Retry waits a fixed time. Is there backoff, jitter and a limit?"
        if SELECT_ALL.search(line) and not BOUNDED.search(nearby(lines, i, 0, 3)):
            yield 7, i + 1, "SELECT * with no LIMIT. How big can this get?"
        elif ORM_ALL.search(line):
            yield 7, i + 1, "Loads every row. How big can this get?"
        if NAIVE_TIME.search(line):
            yield 8, i + 1, "Time with no time zone. What happens at month end or a clock change?"
        if EXCEPT_LINE.match(line):
            following = next((l.strip() for l in lines[i + 1:i + 4] if l.strip()), "")
            if following in ("pass", "continue", "..."):
                yield 9, i + 1, "Error caught and ignored. Would anyone notice?"
        if EMPTY_CATCH.search(line):
            yield 9, i + 1, "Empty catch block. Would anyone notice?"
        if OPEN_ASSIGN.match(line):
            yield 10, i + 1, "File opened without 'with'. Is it always closed, even on errors?"
        if FLOAT_USE.search(line) and MONEY_WORD.search(line):
            yield 12, i + 1, "Money held as a float. Totals can drift by pennies."


def is_test(path):
    name = path.name.lower()
    parts = {part.lower() for part in path.parts[:-1]}
    return (name.startswith("test") or name.endswith(("_test.py", ".test.js", ".test.ts",
            ".spec.js", ".spec.ts", "tests.cs", "test.java", "_test.go"))
            or bool(parts & {"test", "tests", "__tests__", "spec"}))


def source_files(folder, include_tests=False):
    folder = Path(folder)
    for directory, subdirs, files in os.walk(folder):
        subdirs[:] = sorted(d for d in subdirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            path = Path(directory) / name
            if path.suffix.lower() not in SOURCE:
                continue
            relative = path.relative_to(folder)
            if not include_tests and is_test(relative):
                continue
            yield relative, path


def scan(folder, include_tests=False):
    """Return {"files": n, "skipped": [...], "hints": [{pattern, name, where, message}]}."""
    hints, count, skipped = [], 0, []
    for relative, path in source_files(folder, include_tests):
        try:
            if path.stat().st_size > MAX_BYTES:
                skipped.append(f"{relative.as_posix()} (larger than 1 MB)")
                continue
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as error:
            skipped.append(f"{relative.as_posix()} ({error.strerror or error})")
            continue
        count += 1
        for number, line, message in hints_for_file(lines):
            hints.append({"pattern": number, "name": PATTERN_NAMES[number],
                          "where": f"{relative.as_posix()}:{line}", "message": message})
    hints.sort(key=lambda h: (h["pattern"], h["where"]))
    return {"files": count, "skipped": skipped, "hints": hints}


def plural(count, word):
    return f"{count} {word}{'s' * (count != 1)}"


def cmd_scan(args):
    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Error: {folder} is not a folder.", file=sys.stderr)
        return 1
    result = scan(folder, args.include_tests)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    hints = result["hints"]
    files = {h["where"].rsplit(":", 1)[0] for h in hints}
    print(f"3am scan: {plural(len(hints), 'hint')} in {plural(len(files), 'file')} "
          f"({plural(result['files'], 'source file')} read)")
    for item in result["skipped"]:
        print(f"Not read: {item}")
    print("These are places to look, not proven bugs. Read the code around each one.\n")
    for number in sorted({h["pattern"] for h in hints}):
        group = [h for h in hints if h["pattern"] == number]
        print(f"{number}. {PATTERN_NAMES[number]}")
        for hint in group[:PER_PATTERN]:
            print(f"   {hint['where']}  {hint['message']}")
        if len(group) > PER_PATTERN:
            print(f"   ...and {len(group) - PER_PATTERN} more (use --json to see all)")
        print()
    print("Patterns 2, 3, 6 and 11 need reading, not searching. See: python 3am.py patterns")
    print("To rank and prove one, use the 3am skill in an AI agent, or PROMPT.md in any AI chat.")
    return 0


def read_patterns():
    text = PATTERNS_FILE.read_text(encoding="utf-8")
    patterns = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        title, _, rest = block.partition("\n")
        match = re.match(r"(\d+)\. (.+)", title.strip())
        if not match:
            continue
        at3 = re.search(r"\*\*At 3am:\*\* (.+)", rest)
        spot = re.search(r"\*\*Spot it:\*\*\n((?:- .+\n?)+)", rest)
        patterns.append({
            "number": int(match.group(1)), "name": match.group(2),
            "at_3am": at3.group(1).strip() if at3 else "",
            "spot_it": [line[2:].strip() for line in spot.group(1).splitlines()] if spot else [],
        })
    return patterns


def cmd_patterns(args):
    patterns = read_patterns()
    if args.json:
        print(json.dumps(patterns, indent=2))
        return 0
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("The 12 failure patterns 3am looks for. Check your code against each one.\n")
    for p in patterns:
        print(f"{p['number']}. {p['name']}")
        print(f"   At 3am: {p['at_3am']}")
        for hint in p["spot_it"]:
            print(f"   [ ] {hint}")
        print()
    print(f"Full details, with how to prove and fix each: {PATTERNS_FILE.relative_to(ROOT).as_posix()}")
    return 0


TEMPLATE = {
    "time": "03:07",
    "title": "Describe the failure in one plain line",
    "where": "path/to/file.py:42",
    "pattern": "1. Retry without idempotency",
    "likelihood": 2,
    "impact": 3,
    "evidence": "NOT PROVEN",
    "story": "What happens at 3am: the trigger, what the code does, and what customers see.",
    "fix": "The usual fix, in one line",
}


def cmd_new(args):
    path = Path(args.file)
    if path.exists() and not args.force:
        print(f"Error: {path} already exists. Use --force to replace it.", file=sys.stderr)
        return 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(TEMPLATE, indent=2) + "\n").encode("utf-8"))
    print(f"Wrote {path}. Fill it in, then draw the card:")
    print(f"  python 3am.py card {path}")
    print("likelihood and impact are 1 to 3. evidence is PROVEN, NOT PROVEN or FIXED.")
    return 0


def cmd_card(args):
    import render_card

    output = args.output or str(Path(args.incident).with_suffix(".svg"))
    return render_card.main([args.incident, "-o", output])


def cmd_prompt(args):
    try:
        text = PROMPT.read_text(encoding="utf-8")
    except OSError as error:
        print(f"Error: cannot read {PROMPT.name}: {error}", file=sys.stderr)
        return 1
    if args.output:
        Path(args.output).write_bytes(text.encode("utf-8"))
        print(f"Wrote {args.output}. Paste or upload it into any AI chat.")
        return 0
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(text)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="3am", description="Look for the bug that will wake you up at 3am. No AI needed.")
    commands = parser.add_subparsers(dest="command", metavar="command")
    commands.required = True

    scan_cmd = commands.add_parser("scan", help="list places worth checking, by pattern")
    scan_cmd.add_argument("folder", nargs="?", default=".")
    scan_cmd.add_argument("--include-tests", action="store_true", help="also read test files")
    scan_cmd.add_argument("--json", action="store_true", help="print the hints as JSON")
    scan_cmd.set_defaults(run=cmd_scan)

    patterns = commands.add_parser("patterns", help="print the 12 failure patterns as a checklist")
    patterns.add_argument("--json", action="store_true")
    patterns.set_defaults(run=cmd_patterns)

    new = commands.add_parser("new", help="start an incident file from a template")
    new.add_argument("file", nargs="?", default="3am-report/incident.json")
    new.add_argument("--force", action="store_true", help="replace the file if it exists")
    new.set_defaults(run=cmd_new)

    card = commands.add_parser("card", help="draw the incident card as an SVG")
    card.add_argument("incident", nargs="?", default="3am-report/incident.json")
    card.add_argument("-o", "--output", help="SVG to write (default: next to the JSON)")
    card.set_defaults(run=cmd_card)

    prompt = commands.add_parser("prompt", help="print the skill as one prompt for any AI chat")
    prompt.add_argument("-o", "--output", help="write it to a file instead")
    prompt.set_defaults(run=cmd_prompt)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
