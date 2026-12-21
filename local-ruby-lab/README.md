# Two-copy lending desk

Use Ruby 3.3. No external gems are needed. In this folder run the tests, then launch the program.

~~~sh
ruby --disable-gems tests.rb
ruby --disable-gems lending.rb --trace
~~~

Enter a batch on one line. Each new line starts a fresh desk. Use Ctrl+D on Linux to finish. Omit --trace for just the final report.

Two copies can be out at a time. +A requests a book for reader A. -A returns it. Use a single uppercase ASCII letter for each reader. A third reader joins the queue. Returning a copy promotes the first waiting reader immediately. Duplicate requests and returns without a loan are rejected. Malformed commands, including empty fields, are invalid.

| Batch | Borrowers, queue, promotions, rejected, invalid |
|---|---|
| +A,+B,+C,-A | BC - 1 0 0 |
| +A,+B,+C,+D,-C,+C | AB CD 0 2 0 |
| +A,+B,+C,-A,+D,-C | BD - 2 0 0 |

A dash means the list is empty. Both lists preserve their current order. A borrower who returns a book may request it again.

## Practice

Copy the folder and replace the bodies of request and give_back with a placeholder. Use the fixtures to restore each behaviour. Then try adding !A to remove a waiting reader without disturbing the order of the others. Add tests for cancellation of the first, middle and last waiting readers.

The tests check eight exact reports and all 16,807 five-event sequences over seven sample commands. After every event they check the capacity, uniqueness and queue rules. These invariants alone cannot establish correct promotion order, so keep the exact fixtures too.
