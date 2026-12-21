# JavaScript mastery checklist and THREADLY cart

## Start here

Use Learn → JavaScript. Read the example, predict the console output and run the coding mission. In the new labs, type one JSON value in custom input, such as [4,2] or "Mira". The starter reads it as x and prints the returned value. Keep both wrapper lines. Earlier labs have their own input formats.

## 1 · Trace a program

Track type and value separately for "2"+3 and Number("2")+3. Trace digit extraction for 302 and zero. Rewrite the loop as a function, explain the termination condition and test a negative number.

## 2 · Design a data pipeline

Take a list of product records. Reject missing SKUs, group sizes by SKU, remove duplicate sizes and sort prices numerically. Confirm the source array remains unchanged. Explain how object identity affects duplicate detection.

## 3 · Protect state

Build an inventory class with a private count. Write down its invariants before implementing add and remove. Produce tests for zero stock, an exact sellout and a rejected sale. Then make a repeatable generator of available sizes.

## 4 · Split modules

Create prices.js exporting a shipping function with module.exports. In main.js use require("./prices.js") and assert outcomes for 0, 149999 and 150000 paise. Run main.js in Workshop. Repeat using an ES module pair outside Workshop.

## 5 · Diagnose asynchronous work

Predict the order of synchronous logs, Promise handlers and a zero-delay timer. Compare Promise.all and allSettled with one rejection. Simulate two searches finishing in reverse order and discard stale data. Repeat with a batch size of two.

## 6 · Build the browser version

Open Workshop → THREADLY JavaScript cart. Export and extract the ZIP. Edit practice.js beside starter.html. Implement change, totals and restore. Rebuild view.js in a copy with keyboard-accessible buttons, event delegation and a live status region. Use the reference index.html only after your own attempt.

## Assessment · 100 points

Award 10 points for each demonstrated result. Check loop termination, numeric conversion, immutable updates, collection ordering, independent module tests, rejection handling, stale-result protection, per-size quantities, delivery boundaries and accessible recovery after reload. Aim for 90 or above and fix every incorrect total. Repeat a week later without the reference.

## Scope

Node evaluates the language labs. DOM and network exercises use test data there. Complete the actual browser work in the exported project. Web Studio deliberately excludes active scripts. Frameworks, deployment, advanced browser profiling and live service integration need further practice.

## JavaScript · 50 independent practice challenges

### Practice method

These are independent tasks. Write your own tests before coding. For each task record the example, a boundary input and one invalid input. Explain what the result should be and compare it with the program.

### 1 · Type audit

Classify each value as null, array or its typeof string. For [null,[],0] expect null, array, number as labels.

### 2 · Numeric admission

Accept only nonblank finite numeric strings. Check that " 5 " passes and "5px" fails.

### 3 · Time conversion

Convert nonnegative seconds to padded hh:mm:ss. For 3661 expect 01:01:01.

### 4 · Clock wrap

Move a 24-hour clock forward or backward by signed hours. From 1 minus 3 expect 22.

### 5 · Digit count

Count decimal digits without string conversion. Check zero has one digit and −302 has three.

### 6 · Prime filter

Keep primes from a list. From [−3,0,1,2,4,7] keep 2 and 7.

### 7 · Fizz rule

Return F for multiples of 3, B for 5 and FB for both. Verify 15 gets only FB.

### 8 · First repeat

Return the first value encountered twice. In [3,2,2,3] return 2.

### 9 · Longest run

Count the longest consecutive equal run. For [1,1,2,2,2,1] expect 3.

### 10 · Balanced signs

Return positive, negative and zero counts. For [1,−2,0,0] return [1,1,2].

### 11 · Closure pair

Create two independent counters, increment the first twice and the second once. Verify 2 and 1.

### 12 · Compose three

Pass a value through increment, doubling and squaring. Starting at 2 should yield 36.

### 13 · Limit calls

Wrap a function so it executes only twice and then returns null. Count actual calls.

### 14 · Rest average

Compute the mean of any number of arguments. Return null for no arguments.

### 15 · Palindrome

Ignore spaces and case when testing a phrase. Verify Never odd or even.

### 16 · Code-point reversal

Reverse A😀B without splitting the emoji. Explain why combined accents remain a separate problem.

### 17 · Initials

Take initials from trimmed space-separated words. Ada Lovelace becomes AL. Handle blank text.

### 18 · Unique intersection

Keep distinct values common to two lists in first-list order. [3,3,1,2] and [1,3] yield [3,1].

### 19 · Frequency ties

Return all most frequent values in first-seen order. [2,1,2,1,0] yields [2,1].

### 20 · Chunking

Split a five-item list into groups of two. Verify lengths 2, 2 and 1. Reject zero size.

### 21 · Range queries

Build prefix sums once. For [4,3,2] verify the half-open range [1,3) sums to 5.

### 22 · Peak window

Return the earliest starting index of the best two-item sum. For [1,3,1] expect 0.

### 23 · Two-pointer merge

Merge sorted arrays while removing duplicates. [1,2] and [2,3] give [1,2,3].

### 24 · Matrix diagonal

Sum both diagonals of a square matrix once per cell. For rows 1–3, 4–6, 7–9 expect 25.

### 25 · Pair indices

Return indices of two entries adding to the target. For [4,4] and 8 expect [0,1].

### 26 · Safe patch

Apply only permitted profile fields. Verify an update cannot change id and can clear a display name.

### 27 · Inventory diff

Compare two maps and label additions and removals. An SKU present only yesterday must appear as removed.

### 28 · Grouped sizes

Group by SKU and retain distinct sizes in first-seen order. M, S, M becomes M, S.

### 29 · Numeric tie break

Order products by price then ascending SKU. Confirm equal prices preserve that second rule.

### 30 · Circular buffer

Retain only the latest three messages. After A through E expect C, D, E.

### 31 · Request pool

Process six delayed tasks with at most two active. Track the peak and verify output order.

### 32 · Retry schedule

List exponential delays starting at 100 ms, capped at 500 ms. First four should be 100, 200, 400, 500.

### 33 · Mixed results

Use allSettled to separate fulfilled zero from rejection. Keep source indices in both lists.

### 34 · Timeout cleanup

Race a resolved promise against a timer. Clear the timer and verify its callback never fires.

### 35 · Latest query

Resolve search B before earlier search A. The displayed result must remain B.

### 36 · Page cursor

Read batches until a missing next cursor. Reject repeated cursors to prevent a loop.

### 37 · UTC boundary

Compare 23:59:59Z with the next second. Confirm the UTC date changes.

### 38 · Strict price

Convert 12.9 to 1290 paise. Reject 12.999 and leading negative signs.

### 39 · Stable event log

Apply unique event IDs once. Adding 5 twice with the same ID changes the balance by 5.

### 40 · Tree depth

Find the deepest level of a nested tree. A root alone has depth one and a null tree zero.

### 41 · Live filter

Filter a local catalog as text changes. Clearing the query must restore all products.

### 42 · Accessible status

Announce the count in a polite live region after a filter. Check the empty result has a readable message.

### 43 · Delegated removal

Remove an item by clicking an icon inside its button. Confirm adjacent items remain.

### 44 · Focus recovery

Delete the last visible row. Focus should return to a useful control, verified with the keyboard.

### 45 · Save validation

Load a record with an unsupported version and display a recoverable empty state.

### 46 · Size separation

Add Dune S and Dune M. Removing one must preserve the other.

### 47 · Stock boundary

Try adding a sixth identical item. Verify five remain and the action produces feedback.

### 48 · Delivery threshold

Check delivery on 0, 149999 and 150000 paise. Expected fees are 0, 5000 and 0.

### 49 · Offline reload

Disable network access and reload the local catalog. Confirm all three illustrations and prices remain available.

### 50 · Independent rebuild

Recreate the bag from the contract without reading cart.js. Run the supplied suite, add five tests and explain one bug you found.

## JavaScript · guided projects and final assessments

### Guided 01 · Grade book

Accept a JSON list of integer marks. Check each is 0 through 100. Calculate count, mean and pass count at 40. Make the empty mean null. For [39,40,71] verify three scores, mean 50 and two passes. Add a grade histogram without changing the input.

### Guided 02 · Unit converter

Build pure functions for centimetres to metres and Celsius to Fahrenheit. Put them in units.js. Dispatch by a unit key in main.js. Verify 250 cm gives 2.5 m and −40°C gives −40°F. Reject blank input. Add a round-trip test with a small tolerance.

### Guided 03 · Text index

Read a paragraph, normalize ASCII case, split into words and count with Map. Sort by frequency descending then word ascending. For “red blue red” return red twice and blue once. Preserve original input. Explain what changes for multilingual text.

### Guided 04 · Attendance tracker

Represent each day by a Set of student IDs. Make duplicate check-ins harmless. Return the union and the IDs attending every day. For [A,B] and [B,C] check that only B attended both. Add a day with no attendees.

### Guided 05 · Expense journal

Store amounts as integer paise. Parse text with at most two decimals. Group entries by category and derive the grand total. Two entries of 0.10 and 0.20 in one category must total 30 paise. Report malformed rows by index.

### Guided 06 · Reading queue

Write enqueue, serve and undo. Use a read cursor and a stack of successful actions. Serve A then undo and confirm A is next again. Test an empty queue. Explain when consumed entries can safely be discarded.

### Guided 07 · Stock module

Export a Stock class from inventory.js. Keep counts private and validate each signed change. Run assertions in main.js. From 4 units reject −5 then accept −4. Verify that the failed operation had no effect. Add a second independent product.

### Guided 08 · Local quiz

Create three questions with choices and correct indices. Render one question at a time with labelled radio buttons. Prevent empty submissions. Track score once per question. A perfect run gives 3/3. Restart and confirm stale selections disappear.

### Guided 09 · Async search

Create two local promise-returning searches with different delays. Use a request counter and render only the current result through textContent. Start red then blue, finish blue first. The view must stay blue. Add a current-request failure and a retry button.

### Guided 10 · Storage migration

Read an older saved list of product IDs. Convert it into a versioned array of objects with grouped quantities. Reject unsupported versions. Save and reload the result. Two A items should restore as one line with quantity two. Test corrupt text and disabled storage.

### Checkpoint 1 · Receipt calculator

After functions and arrays, read price strings and quantities, validate each row and print subtotal and count. Test empty input, zero, invalid precision and repeated products. Award five points each for correct arithmetic, validation, separation into functions and four passing tests.

### Checkpoint 2 · Catalog engine

After collections and modules, index products by SKU, reject duplicates, filter by size and rank by price without mutation. Test ties, missing sizes and a repeated query. Award five points each for indexing, filtering, stable ordering and immutability evidence.

### Checkpoint 3 · Async inventory

After browser work, load three mock inventory sources with one failure. Retain successful rows, display a retry action, prevent stale results and expose loading status. Award five points each for partial success, error recovery, race handling and keyboard access.

### Final 1 · THREADLY shopping bag

Extract the Workshop project. Implement practice.js, pass node main.js practice and then rebuild view.js independently. Verify delivery, distinct sizes, stock caps and restoration. Demonstrate keyboard operation. Explain why prices come from the catalog. Keep saved test evidence and screenshots.

### Final 2 · Study planner

Build a local planner with due dates, priorities, a filter and a completion history. Use a reducer, a versioned save and a UTC date utility. Handle leap day and corrupt saves. Demonstrate that undo survives a filter change and that equal priorities keep predictable order. Provide a test script and usage guide.

### Final 3 · Library dashboard

Implement independent books and loans modules plus an accessible search and returns view. Simulate delayed results and partial failures. Reject double loans, apply repeated returns only once and recover from malformed data. Test two overlapping searches. Supply architecture notes and a reproducible demo.

### Final scoring

For each final award 20 points each for the data model, correct transitions, accessible interface, failure recovery and independently written tests. Require evidence for every award. Aim for 85/100 and retest every lost or duplicated record before moving on.

## JavaScript · quick reference

### Input and output

Read one JSON value with JSON.parse(text). Print structured output with console.log(JSON.stringify(result)). A printed string from console.log differs from a JSON string with its surrounding quotes.

### Decisions

Use === for strict equality, ?? for missing values, ?. for optional access and Number.isFinite for finite numbers. Check the empty string before numerical conversion.

### Data

Use slice for a copy, map for transformation, filter for selection, find for the first match and reduce with an initial value for aggregation. Sort a copy with (a,b) => a-b for numbers.

### Collections

Use new Set(values) for uniqueness and new Map() for keyed records. Test membership with has. Use Object.entries for own enumerable string keys. Spread is shallow.

### Functions

Use a closure for private local state. Bind an ordinary method when passing it as a callback that needs its receiver. A block-bodied arrow requires an explicit return.

### Promises

Use all when every result matters, allSettled for independent outcomes, any for the first fulfillment and race for the first settlement. Use finally for cleanup. Empty any rejects and empty race stays pending.

### Browser

Use querySelector to locate elements and textContent for text. Handle submit on the form. Delegate clicks with closest and a containment check. Validate restored data and handle unavailable storage.

### Verification

Test a normal case, an exact boundary, an empty value and a rejected update. Check the original state after a failed action. A correct output alone cannot prove the intended algorithm was used.
