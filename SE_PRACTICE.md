# Software Engineering & System Design

Open the mastery guide in CodeQuest to use the simulator.

## The last seat · design studio

### Start here

Imagine you run ticket sales for a college festival. Two students see the last seat at the same time. Promise that at most one gets a confirmed booking and that refreshing a receipt never consumes another seat. Try the schedule above before you read the solution.

### Prerequisites and pace

You need Python lists, loops, functions, sets and dictionaries. Start with one chapter per session. Predict each output, open the coding lab and try a boundary case before revealing a hint. Then explain one limitation of the model. The small trace may illustrate just one part of the lab.

### Chapters 1–3 · Specify and test

Write a story for a buyer and one for the event organizer. For each, specify a measurable condition and link it to a test. Change one boundary in your implementation and show which test fails. Explain the difference between exercising a branch and detecting an error.

### Chapters 4–6 · Draw boundaries

Sketch browser → booking service → inventory store. The browser sends intent. The service validates it. The store must enforce the decision atomically. Put receipt delivery behind an interface so that testing a booking never sends an actual email. Document one rejected alternative.

### Chapters 7–9 · Size the system

State traffic in requests per second and latency in milliseconds. Calculate for a busy minute separately from the daily mean. Distinguish read traffic that can tolerate an old value from writes requiring authoritative stock. Predict dropped work before increasing the buffer.

### Chapters 10–12 · Defend the design

Trace two competing buyers and one retry after a lost response. Identify the atomic write, show the original receipt on replay, then pick a metric that would expose drift. Test every recovery step before trusting it. A local model cannot prove multi-server safety.

### Workshop assignment

Open My Workshop and create The last seat. Run main.py with blank input and explain why the first schedule is wrong. Implement practice.py without opening service.py. Run main.py with CHECK. Then test stock 2 with requests 7 1, 7 1, 8 1 and 9 1 on a single line. Expect OK, OK, OK, FULL and zero remaining.

## Worked design examples

### Trace a transaction

Stock starts at 2. Request 7 asks for 2 and succeeds. The reply is lost. A retry with key 7 and quantity 2 reads the recorded OK before testing available stock. A new request with key 8 now gets FULL. Key 7 with quantity 1 gets CONFLICT. A check for free seats before looking up the key would break the retry.

### Plan a flash sale

Expect 12,000 requests in 60 seconds. The mean is 200 per second. A peak factor of 3 gives 600 per second. A worker tested at 100 per second with a 75% operating target contributes 75. Divide 600 by 75 to obtain 8 active workers. To tolerate one worker failing, provision 9 and verify database throughput under that same load.

### Measure a queue

Begin empty with a waiting limit of 3. At tick one, seven arrive and two finish. Five are left, so three wait and two drop. At tick two one arrives, two finish and two wait. Eight arrivals equal four completions plus two waiting plus two dropped. Use this conservation check after every tick.

### Choose a storage boundary

Put the request key and inventory update in one transaction. If the request already exists, compare the quantity and return the stored result. For a new request, update inventory only if enough remains. Save the outcome and commit. A uniqueness conflict requires reloading the winning record. Keeping a Python dictionary on each server would not enforce this across servers.

### Read the incident

The old cohort failed 4 of 400 requests and the new cohort failed 3 of 100. The new build has fewer failures but a 3% failure rate versus 1%. The two percentage point increase crosses the example rollback threshold. Check traffic mix and the recovery graph after reverting.

## Independent practice · 24 prompts

### Scope

1. Write a measurable requirement for cancellation. 2. Specify the answer to a repeated cancellation. 3. Map both rules to test IDs. 4. Reduce scope to a one-day demonstration and justify one cut.

### Quality

5. Design three tests around the last seat. 6. Show two tests that cover every outcome of two decisions but miss a combination. 7. Replace a real clock with a fake one. 8. Give a case where bisection would mislead you.

### Architecture

9. Draw a dependency cycle and remove one edge. 10. Write an adapter for a price in paise. 11. Explain when splitting receipts into a separate service helps. 12. Compare synchronous receipt delivery with an outbox after a crash.

### Capacity

13. Size workers for 900 requests per second at 60 each with one spare. 14. Find the mean concurrency at 120 per second and 250 ms. 15. Compare a two-second burst with the daily mean. 16. Design a load trace that overloads one of four shards while total capacity is sufficient.

### Correctness

17. Interleave two reservations that oversell. 18. Give a case where a valid retry must return FULL. 19. Show a stale replica after a successful purchase. 20. Explain why a version token cannot make a second request ID idempotent.

### Operations

21. Find the failure allowance for 30,000 requests at 99.9%. 22. Give an example of acceptable data loss and excessive downtime. 23. Choose a rollback metric and a minimum sample. 24. Write a post-incident action with an owner and a test.

### Check selected answers

13. Fifteen workers plus one spare. 14. Thirty concurrent requests on average. 16. With capacity 100 each, loads 150, 10, 10 and 10 drop 50 on the hot shard. 18. A previously declined request keeps its original result even if inventory later increases. 21. Thirty failures.

## Design reviews and assessment

### Checkpoint 1 · Contract

Deliver an acceptance table for zero, exact stock, excess, replay and changed payload. Include expected stock and response for every row. Demonstrate one failing test before a fix and the passing test afterwards.

### Checkpoint 2 · Module boundary

Extract a clock and receipt sender from a booking module. Provide a fake for each and tests for expiry and failed delivery. Explain which module owns inventory and why the notification path cannot sell seats.

### Checkpoint 3 · Peak plan

Given 300 requests per second, 120 ms average residence time and 45 requests per second per worker, estimate concurrency and workers with one spare. Check against 36 average requests in flight and 8 provisioned workers. Identify a bottleneck the arithmetic omits.

### Final A · Reservation service

Submit the Workshop ZIP, an invariant, a retry trace and a transaction design. Pass CHECK and add two tests of your own. Show which saved information prevents a duplicate purchase after a missing response. Include limitations of the in-memory model.

### Final B · Failure review

A worker fails during a flash sale and a stale read shows sold-out seats as available. Present a timeline, estimate drain time and explain how the write path remains correct. Specify an alert, a recovery check and a plan for replaying delayed receipts.

### Self-assessment

Score each final out of 20. Award 5 each for a precise contract, correct reasoning with units, reproducible failure tests and a defended trade-off. Aim for at least 16 on each. Revisit the relevant chapter if any category earns less than 3. These reviews are self-assessed.
