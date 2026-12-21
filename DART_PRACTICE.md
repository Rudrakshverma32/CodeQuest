# Dart practice · Part 41

## Dart · Ticket kiosk

### First run

Start with Variables and output. Trace the sample, predict the second output, then replace print(x) in the lab. Keep the input line. Each submission runs as one Dart command-line file.

### Kiosk rules

Start with three tickets and zero credit. Each 1 or 5 deposits that many credits. Reject a deposit in full if it would exceed ten. T buys one ticket for three credits. A failed purchase counts as one rejection and preserves the balance.

### Refunds and mistakes

R returns the entire balance, even zero. Any other character is invalid. Commands are case sensitive. Use a printable ASCII token without spaces. Read the five report numbers as sales, credit, total refunds, rejected operations and invalid characters.

### Worked example

In 55TTR? the deposits bring credit to ten. The two purchases leave four. R returns four and the question mark counts as invalid. The report is 2 0 4 0 1. Try 515T next. Can you explain why the second five is rejected?

### Accounting check

Accepted deposits must equal three times sales plus refunds plus current credit. Test this after each operation, including rejected deposits. The standalone lab includes a test for this rule.

## Dart · 24 challenges

### Basics

1. Print a padded ticket number.  2. Calculate a five-ride discount.  3. Wrap a time into 24 hours.  4. Separate zero from missing input.

### Collections

5. Sort daily sales.  6. Find unique stops.  7. Count each command.  8. Copy and reverse a fare list.

### Parsing

9. Validate two-letter routes.  10. Parse an optional price.  11. Count Unicode code points.  12. Read a JSON fare object.

### Modeling

13. Create a ticket record.  14. Model stock with an enum.  15. Define an interface for pricing.  16. Build a factory that rejects negatives.

### Async

17. Await a quote.  18. Combine two future prices.  19. Yield one transaction at a time.  20. Sum a finite stream of deposits.

### Audit

21. Record the first failed sale.  22. Count accepted deposits.  23. Track the largest refund.  24. Find the first sold-out command.

## Dart · Project assessments

### Checkpoint 1 · Wallet

Accept 1 and 5 with a limit of ten. Verify that 515 leaves six and rejects one deposit.

### Checkpoint 2 · Stock

Implement purchases with a stock of three. Check credit 2, 3 and 12. The last case must stop after three sales.

### Checkpoint 3 · Refunds

Clear the balance on R. Verify 5R1RR refunds six altogether.

### Final 1 · Kiosk

Implement the five-field report. Compare 55TTT5T with the simulator and explain why sufficient money cannot guarantee a ticket.

### Final 2 · Receipts

Extend the standalone project with one immutable receipt per command. Preserve the original report and reconstruct every balance from the receipts.

### Self-assessment

Give four points for correct reports and two each for boundary tests, explaining the accounting rule and readable functions.
