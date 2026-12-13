# 3am

[![CI](https://github.com/jainiltailor/3am/actions/workflows/ci.yml/badge.svg)](https://github.com/jainiltailor/3am/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

Find the bug that will wake you up at 3am, before it does.

![A 3am incident card at 03:07, proven by a test: two fans get the same seat when booking at the same moment](docs/example-incident.svg)

Your tests pass. Your code review looked fine. Then at 3am a payment reply gets lost, two customers buy the last item at once, or a partner API slows down, and production falls over.

3am is an AI skill for coding agents such as Claude Code. Type `/3am` in your project and it will:

1. **Find** the one bug most likely to cause an outage, out of 12 common patterns
2. **Prove** it with a test that runs on your computer, or say honestly that it could not
3. **Tell the story** of what would have happened, with a shareable incident card
4. **Fix it** when you ask, then rerun the proof and your own tests to show it works

One risk, proven, beats fifty warnings nobody reads.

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

Restart Claude Code after installing so it picks up the skill.

## Use it

Open a project in Claude Code and type:

```text
/3am
```

To focus on one area, add it after the command, for example `/3am payments`.

You get a short report:

```text
3am report: Two fans get the same seat when booking at the same moment

Where:       booking/seats.py:58
Pattern:     2. Check-then-act race
Risk score:  2 × 3 = 6 out of 9
Evidence:    PROVEN
Proof:       python 3am-report/test_seat_race.py
             AssertionError: Seat A12 was sold 2 times
```

followed by what happens at 3am, why your tests miss it, a one-line fix and up to two runners-up. The incident card is saved as `3am-report/incident.svg`.

When you're ready, say **"apply the fix"**. 3am makes the smallest change it can, reruns the proof test (which must now pass) and your existing tests (which must still pass), and marks the card "Fixed and verified". If anything breaks, it undoes its changes.

## What it looks for

| # | Pattern | Typical damage |
|---|---|---|
| 1 | Retry without idempotency | Customers charged or emailed twice |
| 2 | Check-then-act race | Overselling, double bookings |
| 3 | No cleanup on the failure path | Stock, seats or money stuck in limbo |
| 4 | Outbound call with no timeout | Every worker hangs, site stops responding |
| 5 | Retry storm | A small blip becomes a full outage |
| 6 | Unbounded growth | Memory or disk fills up after days |
| 7 | Unbounded query | One big customer slows everything down |
| 8 | Time bomb | Breaks on a date: month end, clock change, expiry |
| 9 | Swallowed error | Data quietly lost, nobody alerted |
| 10 | Resource leak | Connections run out under load |
| 11 | Overlapping scheduled job | Job runs twice, work done twice |
| 12 | Money and precision errors | Totals off by pennies, then by thousands |

Each pattern has a guide to spotting, proving and fixing it in [failure-patterns.md](skills/3am/references/failure-patterns.md). They apply to any language your coding agent can read and test.

## Safe by design

- **Never touches production.** Proof tests use fakes and made-up data, never real services.
- **No passwords or keys.** It doesn't need any, and won't use any it finds.
- **Writes only to `3am-report/`.** Your code is only changed when you ask for a fix.
- **Honest evidence.** A risk is PROVEN only when a test shows it failing. 3am is told never to reshape a test just to get that result.
- **Never commits or pushes** for you.

Add `3am-report/` to your `.gitignore` if you don't want to commit its files.

## Try it on the demo shop

The repo includes a tiny online shop whose tests all pass, but which hides a few outage bugs. It needs Python 3.8 or newer and nothing else.

```bash
cd 3am/examples/demo-shop
python -m unittest discover tests
```

Then type `/3am` in that folder and see what it finds. No spoilers here.

## Results

How 3am does on real open-source projects, including its misses, is recorded in [docs/results.md](docs/results.md). Tried it on your project? [Share what it found](https://github.com/jainiltailor/3am/issues/new?template=result.md), good or bad.

## FAQ

**Does it send my code anywhere?**
3am is a set of instructions for your coding agent. It sends nothing itself. Your code goes wherever your coding agent already sends it, exactly as when you use the agent normally.

**Which languages does it support?**
Any language your agent can read and run tests for. The card script needs Python 3.8 or newer; without Python you still get the report, just no card.

**Why only one risk?**
Because a long list gets ignored. 3am picks the most likely, most damaging risk, proves it and lists at most two runners-up. Run it again after fixing to find the next one.

**What if it's wrong?**
Every report says whether the risk is PROVEN or NOT PROVEN, and shows the command to rerun the proof yourself. If you get a false alarm, please [open an issue](https://github.com/jainiltailor/3am/issues/new?template=result.md) so the patterns can improve.

## Contributing

Ideas for new patterns, better proof techniques and real-world results are very welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE)
