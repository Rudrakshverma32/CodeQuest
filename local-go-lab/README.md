# Shipment reconciliation

Use Go 1.20 or later. Open a terminal in this folder and run `go test -v .`. On a host with cgo, a C compiler and race detector support, also run `go test -race .`.

Run `go run .` and enter one batch per line. Each whitespace-separated token starts a fresh batch. Use tokens under 64 KiB. End standard input with Ctrl+D on Linux or Ctrl+Z then Enter in a Windows console.

| Input | Units, retries, conflicts, invalid rows |
|---|---|
| A=2,B=4,A=02,A=5,broken | 6 1 1 1 |
| x=0,x=4,X=1, | 5 0 0 2 |

Each comma-separated row needs a nonempty case-sensitive ID followed by an equals sign and a decimal integer from 1 to 99. Leading zeroes and a leading plus are allowed. The first valid quantity for an ID wins. An equal repeat counts as a retry. A changed value counts as a conflict and leaves the original unchanged.

## Practice

1. Copy this folder. In the copy replace the body of reconcile with `return Report{}` and remove the unused strings import. Run the tests to see the failures.
2. Restore strings and split the batch. Call parse before updating a map of first quantities. Track four counters in Report.
3. Add a test with two invalid rows before the first valid occurrence of the same ID. Verify the concurrent test still passes.
4. For an extension, output each batch in its original position after processing batches concurrently. Keep one map per batch and wait before printing.

The reference handles each batch in expected linear time in the input size. Splitting allocates a slice of row views. The map holds one entry per distinct valid ID. The concurrent test runs independent calls. The command itself processes batches sequentially.
