# THREADLY returns desk

Use PHP CLI 8.2 or later. Open a terminal in the folder containing tests.php. Run the tests and start the local practice site.

```sh
php -n tests.php
php -n -S 127.0.0.1:8088 -t public
```

Open [the returns desk](http://127.0.0.1:8088/) on this computer. Stop the server with Ctrl+C. The page works locally and stores no customer data. It does not process payments.

Each batch starts with two tees at 49900 paise each and one cap at 29900. T identifies a tee and C identifies a cap. Use comma-separated rows with one product code, a colon and exactly one digit from 1 to 9. Spaces and empty fields are invalid. An oversized request is rejected entirely. A subsequent valid row may still use the remaining units.

| Input | Paise, accepted, rejected, invalid |
|---|---|
| T:1,T:2,C:1,X:5 | 79800 2 1 1 |
| T:3,T:2,C:1 | 129700 2 1 0 |
| C:2,T:2,,X:1 | 99800 1 1 2 |

## Practice

1. Keep tests.php as the specification. Work in a copy of returns.php and reimplement audit. Count rows separately from refunded units.
2. Verify that the remaining goods plus the refund always total 129700 paise. Test an invalid code and a request above the remaining quantity.
3. Edit public/index.php to show row numbers. Submit a literal <b> as an invalid row and confirm the receipt displays the characters as text.
4. Extend the sample catalogue in a separate copy. Update the totals and check the old fixtures before adding new ones.

The web form limits batches to 500 bytes. It computes each receipt independently using the prices in returns.php. Runtime and temporary storage grow linearly with the batch length.
