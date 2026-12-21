# Ruby practice · Part 39

## Ruby · Lending desk

### First run

Begin with Variables and puts. Predict the result on paper. Open the coding lab and replace the echo in each new starter. Keep the line that reads x. The grader runs Ruby with external gems disabled.

### Follow a block

For [2, 3, 4], select(&:even?) keeps 2 and 4. A following map that squares each value produces [4, 16]. Their sum is 20. Try mapping before selecting and explain when the result can change.

### Watch for shared state

Assigning one array to another variable keeps both names pointing at the same object. For independent groups, give each missing key its own array through a hash default block.

### Lending rules

Two copies are available. +A requests one for reader A. -A returns it. Queue new readers when both copies are out. A duplicate request or a return from someone without a copy is rejected. Every malformed field is invalid.

### Worked trace

+A,+B,+C,-A,+D,-C leaves B and D borrowing. C was promoted when A returned a copy. D was promoted when C returned one. The output is BD - 2 0 0. The dash denotes an empty list.

### Check the invariants

Active borrowers never exceed two. No reader appears twice or in both lists. If anyone waits, both copies must be out. Use local-ruby-lab to run the reference tests and add a cancellation rule in your own copy.

## Ruby · 24 challenges

### Basics

1. Format a three-digit book code.  2. Convert minutes into hours and minutes.  3. Sum odd positions using step.  4. Distinguish zero from nil.

### Text

5. Count accented characters and bytes.  6. Normalize a shelf label.  7. Keep trailing fields.  8. Validate uppercase IDs.

### Collections

9. Report the most frequent reader.  10. Keep first-seen IDs in order.  11. Find the earliest duplicate.  12. Group names by initial.

### Objects

13. Track available copies with a reader method.  14. Add a fee policy module.  15. Override a base policy with super.  16. Freeze a report snapshot.

### Blocks

17. Yield adjacent pairs.  18. Build a counter closure.  19. Take five items from a lazy sequence.  20. Use reduce to calculate a running balance.

### Library

21. Record the first rejected event.  22. Calculate maximum queue depth.  23. Export an audit as JSON.  24. Replay independent batches and compare results.

## Ruby · Project assessments

### Checkpoint 1 · Reader IDs

Accept exactly one uppercase ASCII letter. Test A, Z, aa, 0 and an empty field.

### Checkpoint 2 · Waiting list

Append distinct IDs. Report duplicate requests without reordering the list. Include a request by the first reader.

### Checkpoint 3 · Event parser

Split comma-separated commands and preserve trailing empty fields. Explain how malformed events differ from rejected events.

### Final 1 · Lending desk

Complete the two-copy audit. Test a return from a waiting reader and two consecutive promotions. Explain each output field.

### Final 2 · Cancellations

In a local copy allow !A to cancel a waiting request. Reject cancellation of an active borrower. Confirm that the remaining readers still advance in order.

### Self-assessment

Award four points for results, two for boundary tests, two for explaining the queue invariants and two for readable methods. Resolve every failing case.
