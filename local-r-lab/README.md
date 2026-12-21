# Sensor audit · Base R

Run `Rscript --vanilla main.R "80,NA,5,101,,99" --details` in this folder to see the audit table and the report `3 1 2 184 2`. Run `Rscript --vanilla test.R` to check the examples and every four-field combination of eight representative tokens.

Use one comma-separated ASCII token without spaces. NA means missing. Accept one to three digits valued 0 through 100. Count every other field as invalid, including empty fields. Report valid count, missing count, invalid count, total and count at least 80.

Try grouping the rows by station. Each column of the station reports should add up to the corresponding full-batch figure.
