# Changelog

All notable changes to 3am are listed here. Versions follow [Semantic Versioning](https://semver.org).

## [1.1.0] - 2026-12-17

### Added
- `3am.py`: a command-line tool at the top of the repository. It works from a downloaded ZIP with Python 3.9 or newer and nothing to install: `scan` lists places worth checking for 8 of the 12 patterns, `patterns` prints the checklist, `new` starts an incident file and `card` draws it
- `PROMPT.md`: the whole skill in one file, for ChatGPT, Gemini, Copilot or any other AI chat, with notes on what to do when the chat can't run commands. `tools/build_prompt.py` builds it from the skill files, and the tests fail if it falls out of date
- Install steps for every agent that reads `SKILL.md`: one `npx skills add` command, a table of skills folders, and a ZIP for the Claude apps
- Tests for the command-line tool and the prompt

## [1.0.0] - 2026-12-13

### Added
- Full README with usage, safety notes and FAQ
- Results page, contributing guide and an issue template for sharing results
- Proof step: 3am writes a test in `3am-report/` that shows the failure happening, runs it, and reports PROVEN or NOT PROVEN
- Guide to writing proof tests for each of the 12 patterns
- Incident card: 3am draws a shareable SVG of the simulated incident in `3am-report/incident.svg`
- Fix mode: when asked, 3am applies the smallest fix, reruns the proof test and your existing tests, and marks the card "Fixed and verified"
- Tests for the skill and card script, and a GitHub Actions workflow that runs them on every pull request

### Changed
- 3am may now create files inside `3am-report/`, and nowhere else in your project
- 3am never applies a fix unless you ask for one after reading the report

## [0.1.0] - 2026-12-11

### Added
- The `3am` skill: scans a codebase, ranks outage risks by likelihood and impact, and reports the single riskiest one
- Guide to 12 common failure patterns, and the rules for ranking them
- Demo shop with hidden outage bugs, for trying the skill out
