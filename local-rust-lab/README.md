# Rust stockroom

Use a Rust 2021 compiler with its standard library and linker. No external crates are required. Open this folder in a terminal.

```sh
rustc --edition=2021 --test stock.rs -o stock_tests
./stock_tests
rustc --edition=2021 stock.rs -o stock
./stock
```

Enter a batch on one line and press Enter. Each line starts with 50 units and a capacity of 100. End input with Ctrl+D on Linux. On Windows PowerShell use .\stock_tests.exe and .\stock.exe after compiling with a configured Windows Rust toolchain.

| Input | Stock, accepted, rejected, invalid |
|---|---|
| IN:30,OUT:90,IN:0,OUT:05 | 75 2 1 1 |
| OUT:50,OUT:1,IN:02 | 2 2 1 0 |
| IN:50,IN:1,OUT:99 | 1 2 1 0 |

Accept only IN or OUT, a colon and ASCII digits representing 1 through 99. Allow leading zeroes. An empty row or invalid quantity counts as malformed. Reject a valid command that would cross either boundary. Only accepted commands change stock.

## Practice

Work in a copy of stock.rs. Replace the body of change with None and the body of audit with Audit::default(). Run the tests. Implement change until the grammar test passes. Restore audit one branch at a time, testing after each change. For an extension, return the first rejected row number using Option. Keep the original command order within each batch.

The supplied implementation scans the bytes in linear time and retains constant extra state beyond the input. The three tests check command grammar, preservation of stock after a rejected change and the accounting invariant on 24 pairs.
