# 3am

[![CI](https://github.com/jainiltailor/3am/actions/workflows/ci.yml/badge.svg)](https://github.com/jainiltailor/3am/actions/workflows/ci.yml)

Find the bug that will wake you up at 3am, before it does.

3am is an AI skill for coding agents such as Claude Code. Run it in your project and it will:

1. Look for the bug most likely to cause an outage
2. Prove it with a test that runs on your computer, or tell you it could not
3. Write a short incident report of what would have happened
4. Offer a fix, then run the test again to show it works

It never touches production, needs no passwords or keys, and asks before changing your code.

![A 3am incident card at 03:07, proven by a test: two fans get the same seat when booking at the same moment](docs/example-incident.svg)

> **Almost there:** 3am finds, proves and fixes risks. Version 1.0 lands with results from real open-source projects.

## Install

3am works with Claude Code and other coding agents that support Agent Skills (`SKILL.md`).

**macOS or Linux**

```bash
git clone https://github.com/jainiltailor/3am.git
mkdir -p ~/.claude/skills
cp -r 3am/skills/3am ~/.claude/skills/
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/jainiltailor/3am.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse 3am\skills\3am "$HOME\.claude\skills\"
```

Then open any project in Claude Code and type:

```text
/3am
```

To focus on one area, add it after the command, for example `/3am payments`.

After reading the report, ask 3am to **apply the fix**. It changes only what the fix needs, runs the proof test again to show it now passes, and runs your existing tests to check nothing else broke. It never commits or pushes for you.

3am writes its proof test and incident card to a `3am-report/` folder in your project and changes nothing else. Add `3am-report/` to your `.gitignore` if you don't want to commit them.

## Try the demo shop

You need Python 3.8 or newer. Use `python3` if `python` is not found.

```bash
git clone https://github.com/jainiltailor/3am.git
cd 3am/examples/demo-shop
python -m shop
python -m unittest discover tests
```

Every test passes. 3am's job is to find what the tests miss.

## Roadmap

- [x] Demo shop with hidden outage bugs
- [x] [Guide to 12 common outage patterns](skills/3am/references/failure-patterns.md)
- [x] Installable skill that finds and ranks risks
- [x] Prove each risk with a test
- [x] Incident report card
- [x] Fix and verify
- [ ] Results from real open-source projects

## Licence

[MIT](LICENSE)
