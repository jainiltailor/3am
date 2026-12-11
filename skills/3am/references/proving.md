# Proving a risk

A risk is only **PROVEN** when a test that runs on the user's computer shows the failure happening. This guide explains how to write that test.

## What a proof test is

A small, self-contained test that:

1. Sets up the risky situation with fakes and made-up data
2. Runs the real code from the user's project, unchanged
3. Checks for the **correct** behaviour

Because it checks for correct behaviour, the test **fails while the bug exists** and **passes once it is fixed**. The same test later proves the fix works.

## Where it goes

- Write it to `3am-report/` at the project root. Create the folder if needed. Never write anywhere else.
- Name it after the risk, such as `3am-report/test_double_charge.py` or `3am-report/double-charge.test.ts`.
- Use the project's own language, test framework and conventions. If the project has no tests, use the language's built-in test tool (for example Python's `unittest` or Node's `node:test`).
- Make it run by file path from the project root (for example `python 3am-report/test_double_charge.py`). The folder name has a hyphen, so it cannot be imported as a package: inside the test, add the project root to the import path if the language needs it, and in Python put `unittest.main()` under `if __name__ == "__main__":`.
- Do not add dependencies. If the test truly needs one that is not already installed, stop and report NOT PROVEN, saying what is missing.

## Rules for the test

- **No real services.** Replace payment providers, email, HTTP APIs, queues and clocks with fakes in the test. If something would reach the network, it must be faked.
- **No changes to project code.** Import or call it as it is. Patching a function inside the test (for example, making a fake raise a timeout) is fine.
- **Deterministic.** It must give the same result every run. For races, widen the timing window inside the test (for example, add a short sleep in a patched helper that runs between the check and the change) and run several threads.
- **Fast.** Under 10 seconds. Use small delays and small loops, just enough to show the problem.
- **Clear failure message.** The assertion message says what went wrong in plain words, for example: `Customer was charged 2 times for one order`.

## How each pattern is usually proven

| # | Pattern | Test idea |
|---|---|---|
| 1 | Retry without idempotency | Fake that completes the action, then raises a timeout. Count the actions. |
| 2 | Check-then-act race | Several threads act on the last item at once. Count the successes. |
| 3 | No cleanup on failure | Force the second step to fail. Check the first step was undone. |
| 4 | No timeout | Local fake server that never replies. Check the call gives up in time. |
| 5 | Retry storm | Dependency that always fails. Count the calls and time between them. |
| 6 | Unbounded growth | Call many times with new keys. Check the size stays bounded. |
| 7 | Unbounded query | Load many rows. Count queries or rows loaded for one request. |
| 8 | Time bomb | Fake the clock at the risky date. Check the result. |
| 9 | Swallowed error | Force an error. Check the caller is told. |
| 10 | Resource leak | Run the failing path many times. Count open resources. |
| 11 | Overlapping job | Start two runs at once. Check the work happened once. |
| 12 | Money and precision | Awkward amounts. Compare with the exact answer. |

## Running it and reading the result

Run only the proof test, from the project root, with the project's usual test command pointed at that one file. Then decide:

| Result | Verdict |
|---|---|
| Test **fails on your assertion**, for the reason you predicted | **PROVEN** |
| Test **passes** | **NOT PROVEN**: the code handled it. Lower the score by 1 and say so. |
| Test **errors** for another reason (import error, missing dependency, setup problem) | Fix the test and run it again, at most 3 attempts. If it still errors, **NOT PROVEN**, and say what blocked it. |

Never adjust the test until it fails just to get a PROVEN result. If the first honest attempt passes, the verdict is NOT PROVEN.

## What to show the user

- The path of the test file
- The exact command to run it themselves
- The failure line from the output (for example, `AssertionError: Customer was charged 2 times for one order`)
