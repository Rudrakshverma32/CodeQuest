# CodeQuest · Backend Web Development

## Backend mastery checklist and THREADLY orders

### Getting started

Open Learn → Backend Web Development → Anatomy of a request. You need Python functions, dictionaries, exceptions and basic SQL. Read the example, predict the trace and solve the separate lab before revealing hints. A model in a lab takes a line of input. The exported project accepts actual HTTP requests.

### Chapters 1–3 · Trace a request

Type a method, path and body on paper. Separate transport details from application rules. Explain the difference between malformed JSON, unsupported media, invalid quantities and insufficient stock. Include a case where true is not a valid integer. Check what the response contains and what the database must still contain.

### Chapters 4–6 · Protect state

Give a collection a stable sort order and page through it. Save an order using a server price, a guarded stock update and one receipt. Stop the transaction halfway and verify rollback. Repeat a completed request after changing the catalog price. Its original receipt must survive.

### Chapters 7–8 · Separate customers and representations

Design the policy before writing a route. Draw a table of permitted actions by identity and object owner. Compare two language variants of a public catalog and decide which response headers affect reuse. The local demo has a single shared customer. Ownership exercises model policies with already verified identities.

### Chapters 9–11 · Practice failure handling

Work out how much of an end-to-end deadline remains after each dependency. Compare an immediate retry with a bounded delay. Trace a duplicate job and a failed deployment. Record which symptoms appear in a metric and which require a request log.

### Chapter 12 · Ship a local demo

In Workshop choose THREADLY order API. Select main.py, leave input empty and run the reference checks. Edit practice.py and use CHECK as the input for your own work. Export and extract the ZIP. The HTTP adapter needs a local port and runs outside Workshop.

### Run the API

From the extracted project directory run python test_http.py --practice after solving practice.py. Then run python server.py --practice and open http://127.0.0.1:8765/ in a recent browser. Omit --practice to run the reference. Click Send order twice. Compare both responses with the displayed stock. Use Ctrl+C to stop the server.

### Mastery evidence

Save a request trace, two failing tests you wrote yourself, an explanation of rollback and a passing run after the fix. Rebuild the order logic a day later from its contract. Assess the final transfer project independently. Output tests alone cannot assess design reasoning.

## Backend worked order trace

### 1 · From a click to a handler

A customer selects two TEE units and clicks Send order. The form encodes {"sku":"TEE","qty":2} as JSON and sends POST /orders with a key such as first-7. The HTTP adapter checks media type, byte count and key format before decoding the body. The service receives a database connection, the key and a decoded object. Keeping those layers separate lets main.py call the same service without opening a port.

### 2 · Validate meaning

With the correct media type, an unfinished JSON document fails decoding with 400. A complete object containing true as quantity fails with 422. A valid quantity for a missing SKU gives 404 in this API. An existing SKU with too few units gives 409. None should leave a partially saved receipt. These are explicit choices in the project contract.

### 3 · Follow the transaction

Initially TEE has three units at 49,900 paise. The writer starts a transaction, checks for a saved key and reserves two units using a predicate that requires at least two. One row changes. It stores the quantity and agreed price with the key. On commit one unit remains. The first receipt totals 99,800 paise or ₹998. The adapter returns 201 with a Location pointing to the new order.

### 4 · Lose the acknowledgement

Suppose the connection drops after commit. The client cannot infer whether the order exists from a timeout. Sending the same key and payload finds the committed receipt. The API returns 200 and keeps stock at one. Checking stock first would incorrectly reject this replay. A new key with quantity two now gets 409 stock. Reusing first-7 with quantity one gets 409 key_conflict.

### 5 · Reproduce an interruption

In practice.py, deliberately raise RuntimeError("interrupted") after the stock UPDATE when fail is true. Let the exception leave the transaction context. In main.py compare the catalog before and after the call. Verify the orders table is empty too. If stock falls despite the exception, check whether an explicit transaction began before the UPDATE and whether the exception was swallowed.

### 6 · Inspect the competing writers

The HTTP tests release two client threads together. For the final BAG unit, distinct keys produce one 201 and one 409. Matching keys produce one 201 and one 200 with equal receipts. The SQLite writer transaction serializes the decisions. This checks two requests for the same demo customer. It does not test multiple authenticated accounts or a distributed database.

### 7 · Design a production boundary

For multiple customers use a verified identity, scope lookup and uniqueness by owner plus key, and filter receipt reads by owner. Keep secrets and raw order bodies out of logs. Set a retention policy for keys. Plan migrations, TLS termination, capacity limits, monitoring, backups and a restore exercise before considering a real deployment. The teaching server is loopback-only.

## Backend independent challenges

### Request routing

1. Split GET /orders/7?view=short HTTP/1.1 into its method, path and query. 2. Design separate 404 and 405 examples and state the Allow field. 3. Find the UTF-8 length of ₹499 and compare it with the character count.

### Validation

4. Define a response for each of an empty body, a JSON list and an object missing qty. 5. Add tests for 0, true, 1.0 and 5. 6. Write a partial update preserving the difference between omission, null and an empty note.

### Collections

7. Decode tag=blue&tag=soft+tee without losing a value. 8. Sort prices with duplicate values using a secondary ID. 9. Page through IDs 2, 4, 7, 9 two at a time and insert 3 after page one. Compare offset and cursor results.

### Persistence

10. Calculate the total for three units at 19,999 paise. 11. Group four line items by SKU in one SQLite query. 12. Show a stock counterexample where two individual lines pass and their combined request fails.

### Transactions

13. Interrupt the service immediately before receipt insertion. 14. Replay the same order after changing price. 15. Reuse one key for two SKUs and prove one receipt survives.

### Access and caching

16. Write a role-by-action table for buyer and support staff. 17. Give two distinct cache keys for English and Hindi catalog text. 18. Compute remaining freshness for lifetime 90 and age 72, then describe a matching conditional GET.

### Reliability

19. Split a 700 ms budget after 270 ms of work with a 50 ms response reserve and a 300 ms dependency cap. 20. Calculate delays for five retries starting at 40 ms with a 250 ms cap. 21. Trace a queue with capacity four, service two and arrivals 5, 2, 5.

### Observability

22. Compute nearest-rank p95 for 19 observations of 12 ms and one of 900 ms. 23. Calculate the remaining 99 percent budget after 14 failures in 1,000 requests. 24. Design a log entry that supports debugging without storing customer input.

### Operations

25. Specify a readiness check during a database outage. 26. Compare a baseline of 4 errors in 400 requests against 3 in 150. 27. Write an expand-and-contract plan for renaming price to price_paise while previous application versions still run.

### Numerical self-check

3. Six bytes and four characters. 9. Offset repeats 4 on page two while the cursor yields 7 and 9. 10. 59,997 paise. 18. Eighteen seconds. 19. 300 ms. 20. Delays of 40, 80, 160, 250 and 250 ms. 21. Four rejected and two still waiting. 22. 12 ms. Explain why the slow request disappears from that percentile. 23. Four failures over budget. 26. One percent against two percent.

## Backend projects and assessments

### Checkpoint 1 · Catalog contract

Design GET /products and GET /products/ID. Specify the response shape, stable ordering, page limit and missing-item policy. Supply a table of six requests with expected responses. Include a repeated query field and two products with the same price. Verify that a private cost field is absent.

### Checkpoint 2 · Service behavior

Build an in-memory reservation service and then give it SQLite storage. Run the same tests against both. Include replay, key conflict, rollback and selling the last item. Compare the final stock with the sum of successful receipts. Explain why the HTTP adapter need not know SQL.

### Checkpoint 3 · Failure drill

Simulate a delayed warehouse notification and a duplicated event. Record a pending event in the order transaction. Write a worker test in which the first attempt fails and the next succeeds. Show that a later duplicate does not repeat the local effect. Document how an external service would change the guarantee.

### Final 1 · THREADLY orders

Complete practice.py without consulting solution.py. Pass main.py CHECK and test_http.py --practice. Capture a 201, a 200 replay and both types of 409. Add cancellation with a one-time credit. Write two tests for concurrent cancellations and a failed credit, then explain why original receipt prices must remain unchanged.

### Final 2 · Transfer task

Adapt the service to campus equipment loans. A loan reserves a particular item for a date. Two different dates may succeed. Two borrowers cannot reserve the same item on the same date. Define a new uniqueness constraint, owner policy and cancellation rule. Specify how you would test a retry after a server restart.

### Rubric · 20 points

Award four points each for a clear contract, exact validation, correct transactional behavior, independent failure tests and an explanation of operational limits. Treat any duplicate charge, negative stock or unauthorized disclosure as a reason to revise before claiming completion. This rubric is self-assessed.
