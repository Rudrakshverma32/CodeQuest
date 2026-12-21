# Data Science practice · Part 43

## Data Science · Returns audit

### Start with the question

What fraction of accepted orders was returned, and how much revenue remains? Measure orders and money separately. An expensive return can account for a small fraction of orders and most of the revenue.

### Input contract

Enter comma-separated records without spaces. Each must contain one uppercase ASCII letter, one to three ASCII digits and a final K for kept or R for returned. Separate fields with colons. All amounts use whole currency units.

### Keep the first valid order

Invalid rows never reserve an ID. For each ID keep the first valid row and count later valid occurrences as duplicates, even when the amounts differ. A zero-value return still counts as a return.

### Trace the example

A:50:K,B:20:R,A:9:R,bad accepts A and B. The second A is a duplicate and bad is invalid. Of two accepted orders, one was returned. The order return rate is 50%. The refund share is 20 out of 70, about 28.6%.

### Reconcile the totals

Report accepted orders, returns, gross, refunds, net, duplicates and invalid rows in that order. The sample gives 2 1 70 20 50 1 1. Net plus refunds must equal gross. Accepted plus duplicate plus invalid must equal the input row count. A batch without accepted orders has no defined order return rate.

## Data Science · 24 challenges

### Questions

1. Define the unit of analysis for an order file.  2. Compare customer and order counts.  3. Calculate a pooled rate.  4. Distinguish missing from zero.

### Prepare

5. Validate an ID with a full match.  6. Count malformed rows.  7. Keep the latest timestamp per customer.  8. Test a join for duplicate keys.

### Explore

9. Calculate the median by category.  10. Find the most variable week.  11. Flag extreme values using quartiles.  12. Explain one potential source of bias.

### Visualize

13. Choose histogram edges for prices.  14. Label a count axis from zero.  15. Show weekly sales in time order.  16. Compare refund share with return rate.

### Evaluate

17. Simulate a two-observation bootstrap.  18. Compute percentage-point lift.  19. Check for overlapping customer IDs.  20. Explain why correlation alone cannot establish causation.

### Audit

21. Reconcile gross and net.  22. Report rejected order positions.  23. Break ties using IDs.  24. Calculate the effect of keeping the last valid row.

## Data Science · Project assessments

### Checkpoint 1 · Order validator

Classify A:007:K, A:7:Z, a:7:R and A:0:R. Explain why leading zeros are accepted.

### Checkpoint 2 · Identity

Try X:?:K,X:2:R,X:8:K. Verify the invalid record does not block the first valid one.

### Checkpoint 3 · Accounting

Compare one return worth 90 with nine kept orders worth 1 each. Explain the difference between the order rate and the refund share.

### Final 1 · THREADLY audit

Implement the seven-field report. Include all-invalid, duplicate and zero-revenue batches. Check both reconciliation rules.

### Final 2 · Decision memo

Use the local CSV and audit log. Compare the first and last valid policies, quantify the net revenue change and explain which source information would justify each policy.

### Self-assessment

Give four points for correct reports and two each for edge cases, readable code and explaining the denominator and duplicate policy.
