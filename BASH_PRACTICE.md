# Bash & Shell Scripting

## Bash studio · From a line to a ledger

### Begin with one command

Open Your first Bash scripts. Run the example and read it from left to right. Identify the command, the format and the value. Before typing your solution, predict what happens to a name containing two words. Basic familiarity with a keyboard is enough to start.

### Chapters 1–4 · Build confidence

Use Bash 5 for these lessons. Type one script yourself each day. Compare a blank line with a single space and a leading zero with a plain integer. Numeric labs assume small canonical base-ten integers without leading zeroes unless a task explicitly allows padded input. Never pass arbitrary user text to arithmetic.

### Chapters 5–7 · Reuse and parse

Write a function that accepts one argument and a second that accepts many. Check the count before and after forwarding words with spaces. Decide whether a task works with words, whole lines or structured records before choosing read options.

### Chapters 8–11 · Handle failure

Compare a missing field, an empty value and a stored zero. Ask which status your next command will overwrite. Test with a final line missing its newline. Make a small test table with a valid example, a boundary and a malformed record.

### Chapter 12 · Order ledger

In My Workshop create Order ledger and choose main.sh. Run with blank input for the reference. Edit practice.sh to implement report, then run main.sh with CHECK. Use DATA on the first line followed by order rows for a custom reference run. See the assessment brief before comparing your answer with ledger.sh.

### Beyond the runner

The app runs built-ins in an isolated Linux shell. The companion folder local-bash-lab covers real pipelines, grep, sed, awk, sorting, command substitution, redirection and background jobs. Open its README in an extracted copy. Run it in a local Bash terminal, outside CodeQuest.

## Worked Bash examples

### Preserve a name

Suppose the line is Red Hat. With IFS= read -r name the variable contains seven characters including the space. Calling a function with "$name" passes one argument. Passing the two words separately gives two. Use printf '<%s>\\n' "$@" inside the function to see the boundaries.

### Convert a padded amount

The text 008 has three characters. Check its digits and length before using 10# in arithmetic. This yields eight paise. Dividing by 100 gives zero whole rupees and a remainder of eight. A width of two with zero padding turns the remainder into 08, giving 0.08.

### Trace five records

A01:008 saves eight paise. A01:8 is the same sale. A01:9 conflicts with the original. A malformed line counts once as invalid. B02:15 adds fifteen paise. The final output is 2 23 1 1 1. Two accepted, one duplicate, one conflict and one invalid row account for all five inputs.

### Read a fixture

The expression report < sale.txt connects the file to standard input for the duration of the function. The loop reads each row. In mixed.txt the last row has no terminating newline. The leftover-text check saves that row. Remove it in a copy and identify which expected totals change.

### Debug status

If a predicate returns 1 and you print a message, a successful printf replaces the previous status with zero. Capture the original in rc=$? immediately or place the predicate directly inside if. Use a return status to communicate success and standard output for data.

## Independent practice · 24 prompts

### Text

1. Print a literal dollar sign before an amount. 2. Surround a name in brackets without losing spaces. 3. Count ASCII characters in a blank line. 4. Make a label lowercase without changing punctuation.

### Control flow

5. Validate a quantity from 1 to 99. 6. Print the first multiple of seven above a given number. 7. Stop a countdown at a configurable limit. 8. Classify filenames with case and test a dotfile.

### Functions

9. Forward three arguments, one empty. 10. Return failure for missing arguments. 11. Show that a local variable does not overwrite its caller. 12. Parse a repeated -n option and document which value wins.

### Data

13. Reverse a dense array without sorting it. 14. Retain the first occurrence of each word in order. 15. Find the earliest maximum in an all-negative list. 16. Split a name and city while preserving spaces in both.

### Error handling

17. Reject a six-digit price. 18. Show why 008 requires explicit decimal handling. 19. Capture a failing status before logging. 20. Count a final record without a newline.

### Ledger

21. Add a counter for zero-value orders. 22. Save the first conflicting line number. 23. Add two fixtures that separate a replay from a correction. 24. Verify that the four row categories reconcile to the input length.

### Selected checks

3. Zero. 9. The argument count must be three. 12. Document the last valid name if following the course parser. 15. For -8 -2 -2 the first maximum is at index 1. 18. Decimal conversion gives 8. 23. A01:01 followed by A01:1 is a replay, while A01:2 conflicts.

## Bash assessments and project briefs

### Checkpoint 1 · Name formatter

Write a function that keeps internal spaces, removes outer spaces and prints a default for an empty value. Submit five cases including a literal star and a backslash. Explain why the format is constant.

### Checkpoint 2 · Argument parser

Design a command accepting a verbose flag and a required short name. Reject missing values, unexpected arguments and unknown options. Demonstrate two consecutive parses with OPTIND reset.

### Checkpoint 3 · Record audit

Given a file of order rows, report accepted and malformed counts and the first bad line. Include an empty row, a zero amount, a nonnumeric field and a final partial line. Explain peak memory use.

### Final A · Order ledger

Complete practice.sh and pass all four fixtures through CHECK. Add two original cases. Submit the project ZIP and a short explanation of the presence test, validation order and first-wins rule. The model stores one entry per unique ID in memory.

### Final B · Local event report

Use the companion lab to group successful events by ID. Add a report for failure counts. Check missing files, no matches and duplicate IDs separated by other events. Demonstrate how a failed stage can be hidden without pipefail. This task needs a local Bash terminal.

### Scoring

Score each final out of 20, with five points each for correct outputs, robust input handling, independent tests and a clear explanation. Aim for 16 or higher with at least three in every category. Project design and local terminal work are self-assessed.

# Local Bash lab

Use a Bash 5 terminal with awk, grep, sed, sort and uniq. Run the commands from this directory after reviewing pipeline.sh. No installation, network or administrator access is needed when those tools are present. External processes are disabled inside CodeQuest.

1. Run bash pipeline.sh report. Predict the intermediate IDs before the sort. The result lists A01 1 and B02 2. Remove sort in a copy. Explain why uniq only combines adjacent matches.
2. Run bash pipeline.sh failures. Expect two lines. In a copy with no FAIL rows, verify the friendly empty result. Explain why grep status 1 differs from a file error.
3. Run bash pipeline.sh normalize. The anchored sed expression changes only the first label on successful rows and leaves the original file unchanged. Compare the output with events.txt.
4. Run bash pipeline.sh count. The command substitution captures text and removes trailing newlines. Predict what changes if one more success appears. Compare with the count of unique IDs.
5. Run bash pipeline.sh status. With pipefail the whole pipeline fails even though the final command succeeds. Disable pipefail in a copy and compare the pipeline result with the individual stages. Capture both in the same command before another command overwrites them.
6. Run bash pipeline.sh parallel. Expect OK 3 and FAIL 2 in either order. Each background job has a process ID. Waiting for both ensures that failures are observed. Explain why output order is not guaranteed.
7. In Bash run bash pipeline.sh wrong 2>&1 followed by echo "$?" on the next line. Verify that the usage error returns 2. Compare with bash pipeline.sh report. Redirection order matters because 2>&1 copies the destination currently used by standard output.
8. Run bash -n pipeline.sh to check syntax. Run bash -x pipeline.sh report to inspect expanded commands on this synthetic data. Never enable tracing around secrets. Extend the report to group failures and test a file with an empty final line.
