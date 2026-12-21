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
