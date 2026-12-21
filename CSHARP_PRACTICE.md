# C# practice · Part 36

## C# · Garage lab

### Start with Main

Start at C# program structure. Read the output question before opening each coding lab. For the new exercises the starter reads x. Replace the echo. The editor runs single-file C# 7.2 with Mono on supported Linux installations.

### Check your mental model

Assign an integer array to a second variable and write through the second name. Both names see the update. Clone the array before writing if you need an independent snapshot of its integers.

### Choose a collection

A List preserves positions. A Queue serves the oldest request first. A HashSet answers whether a car is already present. Keep the commands in arrival order and use a set only for current occupancy.

### Garage rules

Start empty with three spaces. Use +A to park A and -A to remove A. Accept one uppercase ASCII letter after a sign. Repeated arrivals, a full garage on arrival and absent departures are rejected. Malformed fields, including empty ones, are invalid.

### Worked audit

+A,+B,+C,+D,-B,+D gives 3 5 1 0. The first three cars fill the garage. D is rejected once. B leaves, then D enters. The counters show occupancy, accepted operations, rejections and invalid fields.

### Check every result

Every field increments exactly one of the three counters. Occupancy stays between zero and three. Rejections and invalid commands leave the set unchanged. The local-csharp-lab folder includes eight executable tests.

## C# · 24 challenges

### Numbers

1. Pad a ticket to six digits.  2. Split seconds into minutes and seconds.  3. Find the first divisor of a composite integer.  4. Convert paise to an invariant decimal amount.

### Data

5. Compare an array alias with a clone.  6. Transpose a rectangular matrix.  7. Count empty fields.  8. Build a case-insensitive tag list.

### Objects

9. Protect a balance with a private setter.  10. Implement two fare policies.  11. Test a virtual method via its base class.  12. Use an event to announce the last available space.

### Collections

13. Undo three edits with a stack.  14. Serve five arrivals in FIFO order.  15. Report repeated IDs with a set.  16. Count arrivals per car in a dictionary.

### Queries

17. Return the two largest distinct scores.  18. Group tags by length.  19. Compare a list snapshot with a live query.  20. Yield only the first valid operation.

### Tasks

21. Await a computed fare.  22. Merge results from independent tasks.  23. Keep the input order of batch reports.  24. Compare sequential and parallel audit results.

## C# · Project assessments

### Checkpoint 1 · Ticket printer

Validate a nonnegative ID and print a four-digit label. Check 0, 12 and 10000.

### Checkpoint 2 · Fare policies

Implement a flat fee and a per-hour fee through one interface. Test zero and three hours. Reject negative durations.

### Checkpoint 3 · Visitor log

Parse signed car IDs. Count visits by car and sort equal counts alphabetically. Include malformed IDs.

### Final 1 · Garage

Finish Garage audit and check all eight local fixtures. Explain why a departure remains legal when full.

### Final 2 · Multiple garages

Process independent batches with Task.WhenAll. Preserve report order and compare with sequential execution. Never reorder commands within a batch.

### Mark your work

Award four points for output, two for boundaries, two for explaining state and two for readability. Fix every failing case.
