# Failure patterns

Twelve ways code that passes its tests still takes production down. For each pattern, 3am needs to know what happens at 3am, how to spot it in code, how to prove it on a laptop, and what usually fixes it.

These patterns apply in any language. The search hints are starting points, not proof: always read the code around a match before deciding it is a risk.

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

---

## 1. Retry without idempotency

**At 3am:** the payment provider takes the money but its reply is lost, the app retries and the customer pays twice. The same happens with emails, webhooks and queue messages.

**Spot it:**
- A retry loop, retry decorator or retry policy around a call that changes something outside the app (charge, send, create, publish)
- No idempotency key, request ID or "already done?" check passed with that call
- Queue consumers that are not safe to run twice on the same message

**Prove it:** replace the external service with a fake that completes the action and then raises a timeout on the first call. Run the code once and count the actions. More than one proves it.

**Usual fix:** send a stable idempotency key (such as the order ID) so the provider ignores repeats, or record the result before retrying and check it first.

## 2. Check-then-act race

**At 3am:** two customers buy the last item at the same moment. Both see one in stock and both orders go through.

**Spot it:**
- Read a value, decide, then write a new value based on the old one (`if stock >= n: stock = stock - n`)
- "Does it exist?" checks followed by an insert, without a unique constraint
- Shared state changed from several threads, workers or requests without a lock, transaction or atomic update

**Prove it:** run the operation from many threads or tasks at once against the same item. To make the timing reliable, add a short delay between the read and the write in the test only (for example by patching a log call or helper that runs in between). If more succeed than should, it is proven.

**Usual fix:** do the check and the change in one atomic step: a conditional update (`UPDATE ... WHERE stock >= n`), a database constraint, a lock or a transaction at the right isolation level.

## 3. No cleanup on the failure path

**At 3am:** an order reserves stock, then the card is declined. The stock is never released, and the product shows as sold out while the shelf is full.

**Spot it:**
- Step A changes something, step B can fail, and nothing undoes A when B fails
- No `try/finally`, `catch`, rollback, compensation or "release" call after a reserve, lock, hold or temp file
- Multi-step writes outside a single transaction

**Prove it:** make step B fail (a declined card, a raised error) and check the state afterwards. If A's change is still there, it is proven.

**Usual fix:** undo A when B fails (`try/except` with a release), do B before A where possible, or put both in one transaction.

## 4. Outbound call with no timeout

**At 3am:** a partner API slows to a crawl. Every request waits on it forever, all workers fill up and the whole site stops responding, not just the feature that uses the partner.

**Spot it:**
- HTTP clients, database drivers, sockets or SDK calls created without a timeout (many libraries default to waiting forever)
- Timeouts set but much longer than the request's own deadline

**Prove it:** point the call at a local fake server that accepts the connection and never answers. If the call is still waiting after a few seconds, it is proven.

**Usual fix:** set connect and read timeouts on every outbound call, shorter than the caller's own deadline.

## 5. Retry storm

**At 3am:** a dependency has a short hiccup. Every client retries instantly and repeatedly, the extra load keeps it down, and a 10-second blip becomes an hour-long outage.

**Spot it:**
- Retries with no delay, a fixed delay, or no limit
- No jitter, so every client retries at the same moment
- Retrying errors that will never succeed (invalid input, declined card, 4xx responses)
- Retries stacked at several layers (client, SDK and caller each retrying 3 times means 27 calls)

**Prove it:** use a fake dependency that always fails and count how many calls one request makes, and how quickly. A count above the documented limit, or retries on a permanent error, proves it.

**Usual fix:** exponential backoff with jitter, a small attempt limit, retry only temporary errors, and retry at one layer only.

## 6. Unbounded growth

**At 3am:** after nine days of uptime, memory or disk is full and the server dies. Restarting fixes it, until next week.

**Spot it:**
- In-memory caches, lists, dictionaries or maps that are only ever added to
- Queues with no maximum size
- Log files, temp files or tables with no rotation, expiry or clean-up job

**Prove it:** call the code path many times (for example 100,000) with different keys and measure the collection's size or memory before and after. If it grows without limit, it is proven.

**Usual fix:** set a maximum size or expiry (LRU cache, TTL), bound the queue, rotate and clean up.

## 7. Unbounded query

**At 3am:** a big customer opens their dashboard. The app loads all 2 million of their rows into memory, or runs one query per row, and the database slows down for everyone.

**Spot it:**
- Queries with no `LIMIT`, paging or filter on data that grows over time
- A query inside a loop over the results of another query (the N+1 problem)
- "Load everything, then filter in code"

**Prove it:** load the test database or fake with a large amount of data (for example 100,000 rows) and count queries or measure time and memory for one request. Growth in line with the data size proves it.

**Usual fix:** paging, limits, filtering in the database, and loading related data in one query.

## 8. Time bomb

**At 3am:** nothing changed in the code, but tonight is the last day of the month, the clocks went back, a certificate expired or a free trial reached day 31.

**Spot it:**
- Local time used where UTC was meant, or naive dates without a time zone
- Date arithmetic by hand (adding 30 days for "a month", assuming 24-hour days or 28-day Februaries)
- Hard-coded expiry dates, years or limits; tokens or certificates with no renewal
- Counters stored in types that will overflow

**Prove it:** freeze or fake the clock at the risky moment (31 January, the day the clocks change, 29 February, just after an expiry) and run the code. A crash or wrong result proves it.

**Usual fix:** store and compare in UTC, use a proper date library for calendar maths, and renew or alert before expiry.

## 9. Swallowed error

**At 3am:** an export has been failing silently for three weeks. Nothing crashed, so nobody noticed until a customer asked where their data was.

**Spot it:**
- Empty `catch` or `except` blocks, or ones that only `pass` or `continue`
- Catching every error type and returning a default value
- Errors logged at debug level, or with no alert, on a path that loses data

**Prove it:** make the operation fail (bad input, a fake that raises) and check whether the caller learns about it. If the call returns success and the data is missing, it is proven.

**Usual fix:** catch only the errors you can handle, let the rest fail loudly, and alert on the ones that lose data.

## 10. Resource leak

**At 3am:** under load, the app runs out of database connections or file handles. Every new request waits and then fails.

**Spot it:**
- Connections, files, sockets, locks or cursors opened without `with`, `using`, `try/finally` or `defer`
- Early `return` or exceptions that skip the close call
- Pools with no maximum, or code that bypasses the pool

**Prove it:** run the failing path many times (for example 1,000) and count open resources afterwards, or give the pool a small size and watch it run out.

**Usual fix:** use the language's scoped clean-up (`with`, `using`, `try/finally`, `defer`) every time.

## 11. Overlapping scheduled job

**At 3am:** the nightly billing job usually takes 20 minutes. Tonight it took 70, the next run started on top of it, and invoices went out twice.

**Spot it:**
- Cron jobs, scheduled tasks or timers with no lock to stop a second run starting
- Jobs that run on several servers at once with no leader or lock
- Jobs that are not safe to run twice on the same data

**Prove it:** start two runs of the job at the same time against the same data and check for duplicated work.

**Usual fix:** take a lock for the job's duration (database, Redis or file lock), make the work idempotent, and alert when a run is skipped or overruns.

## 12. Money and precision errors

**At 3am:** a refund report is a few pennies off on every line. Across a million orders, it adds up to real money and an angry finance team.

**Spot it:**
- Prices or balances stored as floating-point numbers
- Rounding at different steps in different places, or converting between pence and pounds more than once
- Currency mixed with no currency code, or totals that can overflow their type

**Prove it:** run known awkward values through the code (0.1 + 0.2, many small items, a large total, a refund of a discounted item) and compare against the exact answer.

**Usual fix:** store money as whole numbers of the smallest unit (pence, cents) or as a decimal type, and round once, in one place.
