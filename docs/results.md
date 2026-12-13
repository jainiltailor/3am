# Results

How 3am does on real code. Misses are recorded as carefully as hits: a tool that only shows its wins can't be trusted.

## How each run is done

1. Clone the project at a fixed commit and install it as its own README says.
2. Start a new Claude Code session in the project folder and run `/3am` with no extra instructions.
3. Read the report and rerun the proof test by hand.
4. Check the finding against the code and decide one of the outcomes below.
5. If it is a real bug, report it to the project politely, and privately if it could be a security issue. Only list it here once the maintainers have had a chance to respond.

| Outcome | Meaning |
|---|---|
| Real bug | The proof test fails for the stated reason and the risk is genuine |
| Real risk, low impact | The behaviour is real but unlikely to matter in practice |
| False alarm | The code is actually safe; 3am misread it |
| Not proven | 3am could not prove it and said so |

## Runs

| Project | Commit | Language | Finding | Evidence | Outcome | Notes |
|---|---|---|---|---|---|---|
| [demo shop](../examples/demo-shop) | v1.0.0 | Python | Retry without idempotency | PROVEN | Real bug | Planted on purpose; also listed the two other planted bugs as runners-up |

More runs on open-source projects will be added here. To add yours, [open a result issue](https://github.com/jainiltailor/3am/issues/new?template=result.md).
