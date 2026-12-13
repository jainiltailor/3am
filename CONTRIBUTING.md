# Contributing to 3am

Thanks for helping. The most useful contributions are:

- **Results from real projects**, especially false alarms. Use the [result issue template](https://github.com/jainiltailor/3am/issues/new?template=result.md).
- **Better ways to spot or prove a pattern** in [failure-patterns.md](skills/3am/references/failure-patterns.md) or [proving.md](skills/3am/references/proving.md).
- **New failure patterns** that regularly cause real outages. Please include a real-world example and a way to prove it locally.

## How the repo is organised

```text
skills/3am/
├── SKILL.md            # the instructions your coding agent follows
├── references/         # failure patterns, ranking rules, how to prove
└── scripts/            # incident card renderer (plain Python)
examples/demo-shop/     # tiny shop with planted bugs, for trying 3am
tests/                  # tests for the skill files and card script
docs/                   # example card and results
```

## Making a change

1. Fork the repo and create a branch, for example `feat/new-pattern` or `fix/card-wrapping`.
2. Run the tests (Python 3.8 or newer, nothing to install):

   ```bash
   python -m unittest discover -s tests
   cd examples/demo-shop && python -m unittest discover -s tests
   ```

3. If you changed `SKILL.md` or a reference file, try `/3am` on the demo shop and say in your pull request what it reported.
4. Use clear commit messages such as `feat: ...`, `fix: ...` or `docs: ...`.

## Ground rules

- Keep the demo shop's bugs in place. Never commit fixes to `examples/demo-shop/shop/`, and don't add files that describe its bugs.
- Keep the card script free of third-party packages.
- Keep the safety rules in `SKILL.md`: no production access, no real credentials, writes only to `3am-report/` unless asked to fix.
