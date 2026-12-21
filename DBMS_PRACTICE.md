# CodeQuest · DBMS

## DBMS mastery checklist and Campus registration

### Start here

Read SQL joins and basic Python first. A relation is a set of rows with named attributes. A key distinguishes one row from another. The database stores those rows and a DBMS provides the rules and mechanisms for querying, updating and recovering them. In each lab read the Python model, work out its output on paper and then implement the task from the starter. A line of input is provided for each run.

### Chapters 1–3 · Build the model

Interview a registrar. Can a student take the same course twice? If yes, give each offering its own identity and term. Draw two one-to-many links from Student and Offering into Enrollment. A student can have zero enrollments. Test whether an empty offering remains visible in a left join. Explain the difference between a row and a distinct student count.

### Chapters 4–6 · Defend the design

Write every dependency as a sentence before calculating closure. Find all minimal keys and justify why no smaller set works. For each split check reconstruction and local rule enforcement separately. Use the worked design review and then repeat it with a new department rule.

### Chapters 7–8 · Follow one read

Sketch a lookup from root to leaf, then count extra reads for fetching the base tuple. Compare an indexed lookup with a scan when most results qualify. Give your assumptions about caching, buffer count, record width and uniformity. Validate on a copy with EXPLAIN QUERY PLAN.

### Chapters 9–10 · Trace competing writes

Write two columns for writers A and B. Label reads, writes and commits. Draw precedence edges for conflicts, then draw wait edges separately for blocked writers. Explain why two simultaneous attempts for one seat cannot both be confirmed in the project.

### Chapters 11–12 · Recover and operate

Record the last durable log position and each dirty page position. Decide which writes are safe. Explain what happens to committed data after a lost acknowledgement. Try a restore and compare counts, keys and balances. Decide which replica can satisfy a session read.

### Workshop · Campus registration

Create Campus registration in Workshop. Select main.py with empty input for the reference demonstration. Edit practice.py and use CHECK as input to test your implementation. Export your files before attempting cancellation. The tests use two connections with a controlled schedule, not a production server.

### Evidence of mastery

Solve one unseen problem in each chapter without hints. Keep your schema, dependency proofs, numerical traces and failing tests. Revisit any result you cannot explain after a day. Passing the automated exercises checks outputs only. Server deployment, full recovery algorithms and distributed consensus require further study.

## DBMS worked design review

### 1 · Identify the grain

Suppose each row is (S, O, N, C, T, G) for student ID, offering ID, student name, course code, course title and grade. Assume one grade per student and offering. The rules are S → N, O → C, C → T and SO → G. A student repeating a course gets a different offering ID. Storing a current title here would require changing many grades' rows when the course is renamed.

### 2 · Prove the key

Start with SO. Add N through S, C through O, T through C and G through the pair. This covers all six attributes. Neither S nor O occurs on any right side, so neither can be derived from the other attributes. Every key needs both and SO is the only candidate key under these assumptions.

### 3 · Decompose

Separate Student(S,N), Course(C,T), Offering(O,C) and Enrollment(S,O,G). Each listed determinant is now a key in its own relation. Rejoin Enrollment to Student on S, to Offering on O and to Course on C. Each join shares a key of the attached relation, so legal projections reconstruct the original facts. Each dependency is also enforceable inside one table.

### 4 · Change one assumption

If an offering has several instructors, O no longer determines an instructor ID. Add Teaching(O,I) for independent assignments. Joining grades directly to Teaching can repeat each grade once per instructor. Count enrollments before the join or deduplicate the student-offering pairs for your metric.

### 5 · Estimate the plan

Suppose 10,000 enrollments fit 40 per page. A table scan reads 250 pages with a cold cache. A three-level index plus one data page costs four reads for one match in this model. A thousand scattered matches can touch much of the table. Re-evaluate the scan when selectivity falls and state whether matching leaf entries cover the query.

### 6 · Diagnose an anomaly

Capacity is one. A and B both see one seat and each plans to store zero. Two enrollment rows and zero remaining imply two bookings for a one-seat course. A CHECK on the remaining column alone still passes. The project acquires the write transaction before deciding, tests eligibility in the UPDATE and inserts within the same transaction.

### 7 · Recovery exercise

A backup finished at 09:00. A failure occurs at 09:18. The latest replayable log reaches 09:15 and service returns at 09:43. The data gap is three minutes and downtime is twenty-five. A five-minute RPO succeeds but a twenty-minute RTO fails. Compare restored enrollment pairs as well as the balance equation.

## DBMS independent challenges

### Modeling

1. Draw the three schema levels for a marks portal. 2. Represent two sections with the same number in different courses. 3. Decide whether archived grades should survive deletion of a student and defend a policy.

### Algebra

4. Find students with no enrollment using difference. 5. Find students in all core offerings with two nested NOT EXISTS checks. 6. Add an empty requirement set and predict the result before running it.

### Keys

7. Find all keys for ABCD with A → B, B → A and C → D. 8. Derive A → D from A → B, AB → C and C → D. 9. Give the smallest counterexample to C → D.

### Design

10. Split an invoice into customer, header and line tables. 11. Show a lossless join that loses a dependency. 12. Give a counterexample to a student-language and student-hobby split when hobbies depend on language.

### Storage

13. Pack 57 records of 180 bytes into 1024-byte pages with a 24-byte header. 14. Trace LRU on ABACDB at capacity three. 15. Compare range scans in a hash file and linked B+ tree.

### Plans

16. Compare both block join orientations for 12 and 19 pages with six buffers. 17. Count materialized sort transfers for 25 pages with five buffers. 18. Build a skewed equality dataset and measure uniform estimation error.

### Transactions

19. Add a cancellation that can be retried. 20. Simulate a failure after deleting an enrollment. 21. Keep an earlier change while reverting a later one with a savepoint.

### Schedules

22. Construct a three-transaction conflict cycle. 23. Give a two-phase locking schedule that deadlocks. 24. Explain why both doctors can leave under a shared snapshot.

### Operations

25. Select flushable pages at durable position 42 for positions 41, 42 and 45. 26. Detect a stale replica after a write at 51. 27. Find minimum intersection for seven replicas with four reads and five writes.

### Self-check

7. AC and BC. 13. Five records fit, giving twelve pages. 14. Five misses. 16. The costs are 69 and 79 reads. 17. Five runs become two and then one, giving 150 transfers. 25. Positions 41 and 42. 27. At least two replicas overlap.

## DBMS assessments and projects

### Checkpoint 1 · Design

Model a library with several physical copies of one title. Track borrowers, loans and returns. State the key of each table, prevent two active loans per copy and preserve return history. Submit one invalid example for each constraint and a query listing titles with no loans.

### Checkpoint 2 · Plans

Generate 1,000 enrollment rows with one popular offering. Compare a lookup by student against a lookup by offering before and after adding the reverse index. Show unchanged ordered output. Record plans, data distribution and at least one cost ignored by your model.

### Checkpoint 3 · Recovery

Take a copy of a working database. Perform two bookings and one cancellation. Restore the copy and replay a list of committed actions twice using request IDs. Prove the second replay changes neither enrollment pairs nor seats. Explain which data you lose if the action log is missing.

### Final · Campus registration

Implement practice.py independently and run CHECK. Add a cancellation and simultaneous retry scenario. Submit the ER design, dependency proof, two-connection timeline, restored audit and a short explanation of what SQLite does not model about replicated servers.

### Final · Transfer task

Change the domain to booking laboratory equipment. Distinguish an item from a dated slot. Demonstrate that two students can use different slots and cannot take the same slot. Test retry, missing item and failed booking. Identify any new rule that the original pair key cannot capture.

### Rubric · 20 points

Award four each for a justified design, correct constraints, transactional behavior, tests including failures, and explanation of performance and recovery. Require a working rollback and no overbooking before treating the project as complete. This is a self-assessment.
