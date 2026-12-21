# R practice · Part 42

## R · Sensor audit

### First run

Open Vectors and assignment. Trace c(3,8,2) by numbering its entries from one. Keep the input line in the lab and use cat for plain output. The isolated grader loads base R only.

### Reading rules

Split the batch at every comma. NA means missing. Accept one to three ASCII digits valued from 0 through 100. All other fields are invalid, including empty fields and signed numbers. Use a single token without spaces.

### Worked example

For 80,NA,5,101,,99 the valid values are 80, 5 and 99. The missing entry is NA. Both 101 and the empty field are invalid. The three readings sum to 184. Two reach the alert threshold of 80. The report is 3 1 2 184 2.

### Preserve blank fields

Base R strsplit drops a final empty field. Append ,END before splitting and remove just the final marker afterward. Verify that 100, has two fields.

### Check your report

Read the five fields as valid, missing, invalid, total and alerts. The first three counts must sum to the number of fields. Alerts cannot exceed valid readings. The local project also produces an independent audit table.

## R · 24 challenges

### Vectors

1. Reverse a vector.  2. Rotate the first value to the end.  3. Replace negative readings with zero.  4. Compare scalar and vector multiplication.

### Quality

5. Count consecutive missing readings.  6. Distinguish a zero from NA.  7. Find the first invalid index.  8. Compare totals before and after replacement.

### Matrices

9. Compute column sums.  10. Transpose a rectangular matrix.  11. Check the main diagonal.  12. Compare sums by row and column.

### Tables

13. Rank tied observations by ID.  14. Calculate totals by station.  15. Keep unused factor levels.  16. Detect duplicate keys before matching.

### Statistics

17. Calculate an even-sample median.  18. Compute a weighted mean with zero weights.  19. Compare range and variance.  20. Explain the effect of an outlier.

### Audits

21. Validate three-digit codes.  22. Preserve trailing empty fields.  23. Compare two alert thresholds.  24. Track consecutive valid alerts.

## R · Project assessments

### Checkpoint 1 · Parser

Preserve empty fields in ,1,,2, and verify all five positions.

### Checkpoint 2 · Validator

Classify NA, 007, -1, 100 and 101. Explain the difference between a missing observation and an invalid one.

### Checkpoint 3 · Alerts

Count readings at least 80 in 79,80,81,NA. Confirm the missing value changes neither sum nor alert count.

### Final 1 · Sensor audit

Implement the five-field report and compare it with the simulator. Check batches containing only missing or invalid fields.

### Final 2 · Station report

Extend the local project with station IDs. Produce a report per station and confirm that adding the station reports reproduces the full report.

### Self-assessment

Give four points for correct reports and two each for boundary tests, explaining the count checks and readable functions.
