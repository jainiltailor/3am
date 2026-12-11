# Choosing the one risk to report

3am reports **one** risk per run: the one most likely to wake someone up. A list of fifty warnings gets ignored. One proven risk gets fixed.

## 1. Score every candidate

Give each candidate two scores from 1 to 3 and multiply them.

**Likelihood: how easily will this happen in normal use?**

| Score | Meaning | Example |
|---|---|---|
| 3 | Happens under ordinary traffic or ordinary failures | Retrying after a timeout on every checkout |
| 2 | Needs busy periods, unusual data or a slow dependency | Two buyers at the same moment on a popular item |
| 1 | Needs a rare combination of events | A clock change during a job that only runs once a year |

**Impact: how bad is it when it does?**

| Score | Meaning | Example |
|---|---|---|
| 3 | Money, data or many users lost, or the whole service down | Double charges, data deleted, site unresponsive |
| 2 | One feature broken or a group of users affected | Exports failing, a product shown as sold out |
| 1 | Annoying but easy to recover from | A wrong total on an internal report |

**Risk = likelihood × impact.** The highest score wins.

## 2. Break ties

When two candidates have the same score, prefer, in this order:

1. The one that can be **proven** with a local test
2. The one on a path that handles **money or personal data**
3. The one that would be **hardest to notice** without the report (silent beats loud)
4. The one with the **smallest fix**

## 3. Be honest about evidence

Every report states one of these:

- **PROVEN:** a test that runs locally shows the failure happening.
- **NOT PROVEN:** the code looks risky but the test could not show the failure. Say why, and lower the score by 1.

Never describe a risk as proven without a test that fails for that reason. Never invent figures: any impact numbers in a report are labelled as simulated and explained.

## 4. Rules that never bend

- Never run anything against production, staging or a real external service.
- Never use real credentials, keys or customer data. Use fakes and made-up data.
- Write new files only inside the report folder, unless the user asks for a fix.
- Ask before changing any existing file.
- If a risk is a security vulnerability, say so plainly and recommend reporting it privately rather than in a public issue.
