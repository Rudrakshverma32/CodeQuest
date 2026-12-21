# Rust practice · Part 35

## Rust · Stockroom lab

### First steps

Start with Variables and mutability. Predict each output, then open the coding lab. The starter already reads x. Replace the echo and keep the input code. Grading checks output. Review your use of ownership and types separately.

### Move or borrow?

After let b = a for a String, b owns the text. A later read of a fails to compile. Use let b = &a to read through a reference, or let b = a.clone() when both values need independent storage.

### Parse before committing

Use split_once to separate the verb and quantity. Validate the digits, then parse the number. A malformed command is invalid. A well-formed command that would exceed capacity is rejected. Neither changes stock.

### Stockroom rules

Start with 50 units and capacity 100. Separate commands with commas. Accept IN:n or OUT:n with ASCII digits representing 1 to 99. Leading zeroes are allowed. Empty rows count as invalid. Report stock, accepted, rejected and invalid in that order.

### Worked audit

IN:30 reaches 80. OUT:90 would give −10 so stock stays at 80. IN:0 is invalid. OUT:05 reaches 75. The report is 75 2 1 1. The three counters sum to four commands.

### Concurrency check

Move the only sender into a worker. Once it finishes, the receiver can drain all queued messages and stop. Retaining another sender in main can leave the receiver waiting forever.

### Independent practice

Run the three supplied tests in local-rust-lab. Add your own fixtures for maximum capacity and empty fields. Compare sequential audits with one worker per independent batch.

## Rust · 24 challenges

### Foundations

1. Convert minutes to hours and minutes.  2. Format paise with two decimal digits.  3. Sum odd squares up to 99.  4. Find a divisor using a loop expression.

### Ownership

5. Transfer a name into a greeting.  6. Borrow a prefix without cloning.  7. Swap two disjoint slice elements.  8. Show a move error and fix it with a reference.

### Collections

9. Count unique characters.  10. Find the first duplicate in a list.  11. Rotate a queue three places.  12. Sort word counts with stable tie breaking.

### Validation

13. Reject signed quantities.  14. Parse a pair with two fallible steps.  15. Model a missing price with Option.  16. Distinguish a bad command from a denied change.

### Abstractions

17. Write a generic minimum.  18. Implement Display for a receipt.  19. Compare two borrowed labels by length.  20. Use a closure to assign sequence numbers.

### Concurrency

21. Join two independent totals.  22. Collect worker results by index.  23. Close a pipeline without a sentinel.  24. Check the accounting invariant on 100 batches.

## Rust · Project assessments

### Checkpoint 1 · Receipt

Convert nonnegative paise into a bill with two digits after the decimal point. Check 0, 7 and 109.

### Checkpoint 2 · Tag index

Borrow a list of tags and emit unique names in encounter order. Include repeated Unicode tags. Explain why the owner stays usable.

### Checkpoint 3 · Parser

Return a typed command or a descriptive error. Test a missing colon, an oversized number and a signed quantity.

### Final 1 · Stockroom

Complete the stockroom lab. Compare all four output values. Prove that every command increases exactly one counter.

### Final 2 · Parallel audits

Run independent batches on separate threads. Preserve output order by joining handles in input order. Check against the sequential implementation.

### Mark your work

Award four points for correct results, two for edge cases, two for a clear explanation of ownership and two for readable functions. Resolve failed tests before advancing.
