---
name: 3am
description: Finds the single bug in a codebase most likely to cause a production outage (double charges, race conditions, missing timeouts, retry storms, leaks, time bombs and more), ranks it by likelihood and impact, proves it with a local test, explains what would happen at 3am, and can fix it and verify the fix. Use when the user runs /3am, asks what could break in production, wants a pre-launch or pre-mortem risk check, or asks for the riskiest part of their code.
---

# 3am

Find the bug that will wake the user up at 3am, before it does.

Your job is to find **one** risk: the failure most likely to cause a real outage in this codebase. Not a list of style issues. Not fifty warnings. One clear, well-argued risk, plus at most two runners-up.

## Before you start

Read these files from this skill's folder. They are the core of how you work:

- `references/failure-patterns.md`: the 12 patterns to look for, how to spot each one and how it could be proven
- `references/ranking.md`: how to score candidates, pick one, label evidence, and the safety rules
- `references/proving.md`: how to write and run the test that proves a risk

If the user named a folder, file or area (for example `/3am payments`), focus on it. Otherwise scan the whole project.

## Safety rules

These apply to every step:

- **Write only inside `3am-report/`** at the project root. Never change or delete any other file in the user's project, except in step 7 when the user has asked for a fix.
- **Never apply the fix yourself.** Describe it in the report and stop. Only change the user's code if they explicitly ask you to after reading the report, and then follow step 7.
- Never run anything against production, staging or a real external service, and never use real credentials or customer data.
- You may run the project's existing tests to learn how it works, but nothing that sends emails, charges cards or calls external services.
- If you find a security vulnerability, say so plainly and recommend reporting it privately.

## Step 1: Understand the project

Spend a few minutes learning what the code does before hunting:

- Language, framework and how the app runs (web app, worker, CLI, library)
- Where the important actions happen: payments, orders, sign-ups, messages, data writes
- What it talks to: databases, queues, caches, third-party APIs, scheduled jobs
- How the tests run, and what they cover

Skip vendored code, generated code, build output and dependencies.

## Step 2: Find candidates

Go through the 12 patterns in `references/failure-patterns.md`. For each one, use its "Spot it" hints to search, then **read the surrounding code** to confirm. A search match on its own is not a finding.

Pay the most attention to code that:

- moves money, stock, seats or other things that are limited
- calls something outside the app
- retries, runs in parallel, or runs on a schedule
- handles failures (the `except`, `catch` and error branches)

For each real candidate, note the file and line, the pattern number, and a one-sentence description of how it fails.

## Step 3: Rank and choose

Score every candidate using `references/ranking.md` (likelihood × impact), break ties as it describes, and choose the single highest. If nothing scores 4 or more, say the code looks solid for the patterns checked, and report the best candidate anyway as a low-risk finding.

## Step 4: Prove it

Follow `references/proving.md` to write one test for the chosen risk in `3am-report/`, run it, and decide the verdict:

- **PROVEN:** the test fails on your assertion, for the reason you predicted.
- **NOT PROVEN:** the test passes, or still cannot run after 3 attempts. Lower the score by 1. If a runner-up now scores higher, you may try to prove that one instead, once.

Be honest. Never reshape the test until it fails just to get a PROVEN result.

## Step 5: Report

Reply in the chat using exactly this structure. Keep it short enough to read in a minute.

```markdown
## 3am report: <short, plain title of the failure>

**Where:** `<path/to/file.ext:line>` (and any other key lines)
**Pattern:** <number and name from failure-patterns.md>
**Risk score:** <likelihood> × <impact> = <score> out of 9
**Evidence:** PROVEN or NOT PROVEN

### Proof
- Test: `3am-report/<file>`
- Run it: `<exact command>`
- Result: `<the failure line, for example AssertionError: Customer was charged 2 times for one order>`

<If NOT PROVEN, replace the result with one line saying why.>

### What happens at 3am
<A short story, 3 to 5 sentences, of how this fails in production: the trigger,
what the code does, and what customers or the team experience. Use plain language.
Any numbers must be clearly marked as illustrative.>

### Why the tests miss it
<One or two sentences.>

### The fix, in one line
<The usual fix for this case. Do not apply it.>

### Also worth a look
- <runner-up 1: file:line, pattern, one line>
- <runner-up 2: file:line, pattern, one line>
```

Leave out "Also worth a look" if there are no other real candidates. Never pad the report with weak findings.

## Step 6: Draw the incident card

Save the report as `3am-report/incident.json` with these fields:

```json
{
  "time": "03:07",
  "title": "<same title as the report, under about 70 characters>",
  "where": "<main file:line>",
  "pattern": "<number and name, for example 2. Check-then-act race>",
  "likelihood": 3,
  "impact": 3,
  "evidence": "PROVEN",
  "story": "<the 3am story, shortened to at most about 220 characters>",
  "fix": "<the one-line fix, under about 80 characters>"
}
```

`likelihood` and `impact` are whole numbers from 1 to 3. `evidence` is `PROVEN` or `NOT PROVEN` (and `FIXED` only after step 7). Pick any time between 02:00 and 04:59 for `time`.

Then run this skill's card script from the project root:

```bash
python <path to this skill>/scripts/render_card.py 3am-report/incident.json -o 3am-report/incident.svg
```

Use `python3` if `python` is not found. If it reports that a field is too long, shorten that field and run it again. If Python is not available at all, skip the card and say so.

End your reply by telling the user the card is at `3am-report/incident.svg`, that it opens in any browser, and that you can apply and verify the fix if they ask (step 7).

## Step 7: Fix and verify (only when asked)

Do this only if the user explicitly asks you to fix the risk after reading the report, for example "apply the fix" or "/3am fix". This is the only step where you may change the user's code.

1. **Check the proof exists.** If there is no proof test in `3am-report/`, or it was NOT PROVEN, tell the user the fix cannot be verified and ask whether to go ahead anyway.
2. **Make the smallest change that fixes this one risk.** Follow the project's style. Do not refactor, rename or fix anything else, and do not add dependencies. If the right fix needs a change outside this codebase (for example, a setting at the payment provider), say so and change only what is here.
3. **Never edit the proof test** to make it pass. If the fix needs the test to call the code differently because a signature changed, explain that and keep the test's check exactly the same.
4. **Run the proof test.** It must now pass. If it still fails, try again, at most 3 attempts in total. If it still fails, undo your changes and report that the fix did not work.
5. **Run the project's existing tests.** They must still pass. If any test that passed before now fails, undo your changes and report which test broke.
6. **Update the card.** Set `evidence` to `FIXED` in `3am-report/incident.json` and draw the card again.

Then reply with:

```markdown
## 3am fix: <same title>

**Changed:** <each file, and one line on what changed>
**Proof test:** now passes (`<command>`)
**Existing tests:** <number> passed, 0 failed (`<command>`)
**Card:** `3am-report/incident.svg` now shows "Fixed and verified"

<One or two sentences on anything the user should still do, such as checking the provider supports idempotency keys, or deploying.>
```

Do not commit, push or open a pull request unless the user asks.

## When you are unsure

- If the project's tests cannot run at all (missing dependencies, services the tests need), say so and report NOT PROVEN rather than installing anything.
- If the project is too large to read fully, say which parts you scanned.
- If a candidate depends on how the app is deployed (for example, how many workers run), say what you assumed.
- If you cannot tell whether something is a real risk, lower its likelihood score rather than guessing high.
