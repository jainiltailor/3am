# Changelog

All notable changes to 3am are listed here. Versions follow [Semantic Versioning](https://semver.org).

## [Unreleased]

### Added
- Proof step: 3am writes a test in `3am-report/` that shows the failure happening, runs it, and reports PROVEN or NOT PROVEN
- Guide to writing proof tests for each of the 12 patterns

### Changed
- 3am may now create files inside `3am-report/`, and nowhere else in your project

## [0.1.0] - 2026-12-11

### Added
- The `3am` skill: scans a codebase, ranks outage risks by likelihood and impact, and reports the single riskiest one
- Guide to 12 common failure patterns, and the rules for ranking them
- Demo shop with hidden outage bugs, for trying the skill out
