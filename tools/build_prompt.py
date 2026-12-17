#!/usr/bin/env python3
"""Build PROMPT.md: the whole skill in one file, for any AI chat.

Usage:
    python tools/build_prompt.py           # rewrite PROMPT.md
    python tools/build_prompt.py --check   # fail if PROMPT.md is out of date

PROMPT.md is made from skills/3am/SKILL.md and its references. Edit those files,
then run this script. The tests fail if PROMPT.md is out of date.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "3am"
OUTPUT = ROOT / "PROMPT.md"

HEADER = """\
# 3am: instructions for any AI chat

<!-- Built from skills/3am/ by tools/build_prompt.py. Edit those files, not this one. -->

Paste this whole file into ChatGPT, Gemini, Copilot, Claude or any other AI chat, or
upload it as a file. Then share your code and ask: "Find the bug that will wake me up
at 3am."

## Using these instructions in a chat

You are following the 3am skill below. It was written for coding agents that can read a
whole project and run tests. In a chat, adapt it like this:

- Work only from the code the user has shared. If you need a file you have not seen, ask
  for it by name. Say which parts you reviewed.
- "Write only inside `3am-report/`" means: give every file you write (the proof test and
  `incident.json`) to the user, with the path to save it at. Never tell them to change
  their own code unless they ask for the fix.
- You cannot run the proof test on their computer. Give them the test file and the exact
  command to run it, and mark the evidence **NOT PROVEN** until they run it and paste the
  output. Only then decide PROVEN or NOT PROVEN, using the rules below.
- The incident card needs Python. If you cannot run it, give the user `incident.json` and
  tell them to draw the card on their own computer: `python 3am.py card incident.json`.
  They get `3am.py` by downloading https://github.com/jainiltailor/3am (Code, then
  Download ZIP). It needs Python 3.9 or newer and nothing else.
- Never say you ran a test, a command or a check that you did not run.
"""


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def body(text):
    """Drop the --- frontmatter block at the top of a SKILL.md."""
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S).strip()


def relink(text):
    """Make links like (references/x.md) work from the repository root."""
    return re.sub(r"\]\((?!https?:|#|/)", f"](skills/{SKILL.name}/", text)


def build():
    parts = [HEADER.strip(), "---", relink(body(read(SKILL / "SKILL.md")))]
    for reference in sorted((SKILL / "references").glob("*.md")):
        parts += ["---", f"*The rest of this section is `references/{reference.name}`.*",
                  relink(read(reference).strip())]
    return "\n\n".join(parts) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build PROMPT.md from the skill files.")
    parser.add_argument("--check", action="store_true", help="only check it is up to date")
    args = parser.parse_args(argv)

    text = build()
    current = read(OUTPUT) if OUTPUT.exists() else ""
    if args.check:
        if current != text:
            print("PROMPT.md is out of date. Run: python tools/build_prompt.py", file=sys.stderr)
            return 1
        print("PROMPT.md is up to date.")
        return 0
    OUTPUT.write_bytes(text.encode("utf-8"))
    print(f"Wrote {OUTPUT.name} ({len(text):,} characters)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
