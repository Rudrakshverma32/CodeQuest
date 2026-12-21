# Kotlin practice · Part 37

## Kotlin · Transit lab

### First program

Open val, var and functions. Predict the output before running the program. In new exercises the starter already reads x. Keep the input line and replace the echo. Use a top-level fun main() without a package declaration.

### Think in states

When a rider has no active trip, store null. An entry changes that value to a zone. A rejected entry must leave the earlier zone intact. An exit can charge a fare only when an origin exists.

### Validate first

Split the batch at commas. Each token must be exactly I or O followed by one digit from 1 to 5. Count empty fields and malformed codes as invalid. A second entry or an exit while idle is rejected.

### Calculate the fare

A completed trip costs 10 plus 5 per zone of absolute distance. A same-zone trip costs 10. Leaving a trip open costs nothing until checkout. Report fare, completed trips, rejected commands, invalid commands and the open zone or zero.

### Worked audit

I2,I5,O4,X,I1 starts at 2. The second entry is rejected, so the exit at 4 costs 20. X is invalid. The final entry opens a new trip at 1. The report is 20 1 1 1 1.

### Check your work

The number of valid entries equals completed trips plus one when a trip remains open. Reverse the start and finish of a single trip to check fare symmetry. Try the eight batches and 25 zone pairs in local-kotlin-lab.

## Kotlin · 24 challenges

### Basics

1. Convert seconds to minutes and seconds.  2. Print a zero-padded label.  3. Count multiples of four using step.  4. Classify a mark with when.

### Nulls and text

5. Return a fallback for a missing index.  6. Drop malformed numeric tokens.  7. Count nonempty comma fields.  8. Compare UTF-8 byte counts.

### Collections

9. Keep first-seen station names.  10. Group words by initial.  11. Find repeated zone IDs.  12. Keep a rolling history of five events.

### Types

13. Add an extension for valid zones.  14. Copy a fare record with a discount.  15. Implement two fare policies through an interface.  16. Model trip state with a sealed class.

### Pipelines

17. Sum valid fares with mapNotNull.  18. Take two matching values lazily.  19. Use fold to track the highest balance.  20. Build a route description with apply.

### Transit

21. Return the first rejection index.  22. List every completed route.  23. Group fares by origin.  24. Compare the costs of a route and its reverse.

## Kotlin · Project assessments

### Checkpoint 1 · Zone parser

Recognize only one direction and one digit from 1 to 5. Test I0, O5, I01, a lowercase letter and an empty field.

### Checkpoint 2 · History

Use a deque to keep the last three accepted trips. Explain how an empty history differs from a same-zone ride.

### Checkpoint 3 · Fare policies

Implement standard and flat fares behind an interface. Check symmetry and all five possible distances.

### Final 1 · Transit card

Solve Transit card audit and explain the five counters. Test a double entry followed by a valid exit and a dangling entry.

### Final 2 · Fleet report

Give each card its own state. Process interleaved card events and compare the reports with independent runs. Sort output by card ID.

### Mark your work

Award four points for correct outputs, two for boundary cases, two for explaining state changes and two for readable functions. Fix failed cases before advancing.
