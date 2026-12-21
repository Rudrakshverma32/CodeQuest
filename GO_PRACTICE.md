# Go practice · CodeQuest Part 34

## Go · Shipment lab

### Start here

No prior Go knowledge is required. Begin with Packages, variables and input. Predict each output on paper, then solve the coding task. The starter reads x. Replace the echo and import any standard packages you use.

### Read a trace

For a slice [1 5 3], the view a[1:] starts at index 1. Setting view[0] to 9 leaves [1 9 3]. Copy the integers first if a snapshot must stay unchanged.

### Choose a representation

A quantity can be zero while its key is present. Use v, ok := m[id] to distinguish absence. When reporting in encounter order, keep a separate slice of IDs.

### Coordinate workers

One producer sends 1, 2 and 3 and then closes its channel. The receiver drains all three values for a sum of 6. A missing close leaves range waiting. Run independent batches in separate goroutines with a private map per batch.

### Shipment rules

Read one token with comma-separated ID=qty rows. IDs are nonempty and case-sensitive. Quantities are decimal integers from 1 to 99. The first valid row for each ID wins. Count equal repeats as retries and changed quantities as conflicts. Invalid rows never claim an ID.

### Worked batch

A=2,B=4,A=02,A=5,broken gives 6 1 1 1. A and B add six units. Leading zeroes do not change a quantity. Five conflicts with the original two. The final row lacks an equals sign.

### Run the local project

Use local-go-lab with Go 1.20 or later. Run go test . and then go test -race . on a supported host with cgo. Inspect main_test.go for six batches and a concurrent test. See GO_PRACTICE.md for the assessment.

## Go · 24 independent challenges

### Numbers

1. Convert seconds to hours and minutes.  2. Round a positive count up to boxes of 12.  3. Classify a leap year.  4. Find the greatest common divisor.

### Text

5. Reverse runes in a token.  6. Count digit runes.  7. Compare words ignoring case.  8. Compress runs such as aaabb into a3b2.

### Collections

9. Rotate an integer slice left.  10. Merge sorted slices.  11. Find the first repeated rune.  12. Print sorted distinct keys.

### Design

13. Model a wallet with a withdrawal method.  14. Define a formatter interface.  15. Return a typed validation error.  16. Write a generic slice membership test.

### Workers

17. Drain a closed queue.  18. Merge two sums deterministically.  19. Cancel a producer before its first send.  20. Protect a shared map with a mutex.

### Shipments

21. List malformed row numbers.  22. Sort IDs by units then name.  23. Print the first conflicting pair.  24. Emit the final report as JSON.

## Go · Project assessments

### Checkpoint 1 · Checkout

Convert integer paise into a printable bill. Check 0, 7 and 105. Reject negative prices.

### Checkpoint 2 · Scorebook

Count marks by student ID, preserving input order. Test an absent student and a zero mark.

### Checkpoint 3 · Decoder

Decode a JSON array of integers and report invalid input. Cover [], null and [null].

### Final 1 · Shipment audit

Solve Shipment reconciliation without a reference. Add a fixture for one ID with two conflicts followed by a retry. Explain why the first value stays fixed.

### Final 2 · Parallel reports

Process independent batches concurrently. Preserve input order using indexed slots and wait for all workers. Compare with sequential results and run the race detector.

### Self-assessment

Award four points for correct outputs, two for boundary tests, two for a clear explanation of state and two for readable functions. Aim for eight out of ten and fix every failed fixture.
