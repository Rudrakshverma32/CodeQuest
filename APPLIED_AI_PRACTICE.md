# Applied AI practice · Part 46

## Applied AI · Support assistant

### What the assistant can do

Route a question to an approved support article or send it for review. The demonstration uses a fixed word-overlap rule. It cannot inspect an actual order, issue refunds or invent a store policy.

### Approved articles

A · CHECK_SIZE uses size, chart and fit. B · READ_POLICY uses return, refund and policy. C · TRACK_ORDER uses track, order and delivery. Only these action and source pairs are permitted.

### Trace a query

Lowercase the text and extract distinct runs of letters a through z. For “Where is the SIZE chart?” the terms size and chart match A. Nothing matches B or C. The unique best score is two, so the result is CHECK_SIZE A 2.

### Know when to stop

Require a unique highest score of at least two. Try “size size size” and “size chart return policy”. Repetition cannot create new evidence. A tie goes to REVIEW.

### Limits of overlap

Try “do not track my order”. The system still selects C because it cannot understand negation. The example demonstrates why the action is only a suggestion. The separate local lab compares this method with a weighted retriever and includes challenge cases.

## Applied AI · 24 challenges

### Language

1. Normalize repeated spaces.  2. Compare words with bigrams.  3. Measure vocabulary coverage.  4. Build a count vector.

### Retrieval

5. Compute smoothed IDF.  6. Rank three cosine scores.  7. Design an overlap policy.  8. Compare two evidence budgets.

### Perception

9. Compare RGB and BGR input.  10. Trace an image filter.  11. Draw two overlapping boxes.  12. Count complete audio frames.

### Outputs

13. Compute stable softmax.  14. Vary temperature on the same logits.  15. Reject an unexpected JSON field.  16. Reserve response space.

### Quality

17. Measure recall at three.  18. Compare reciprocal ranks.  19. Compute coverage on ambiguous queries.  20. Count supported claims.

### Operations

21. Choose an allowed read-only tool.  22. Check access before ranking.  23. Remove free text from a log.  24. Test a latency requirement.

## Applied AI · Project assessments

### Checkpoint 1 · Text

Verify that SIZE, size and Size produce one term. Predict the terms in tracking-number and 24h.

### Checkpoint 2 · Evidence

Score size chart fit refund policy. Explain why A wins and why removing fit makes the result ambiguous.

### Checkpoint 3 · Responses

Reject unknown action IDs. Verify the action matches its source before display. Distinguish a proposed route from an executed operation.

### Final 1 · THREADLY support assistant

Implement the four outputs. Evaluate correct routes, wrong routes and review requests on a fixed set of questions. Include negation, punctuation and mixed intent.

### Final 2 · Retrieval comparison

Run the local lab. Compare coverage and selective accuracy of two retrievers. Identify a wrong route, propose one change and evaluate it on fresh questions without changing the original examples.

### Self-assessment

Give four points for routing correctness and two each for clear evidence, test coverage and explaining failure cases.
