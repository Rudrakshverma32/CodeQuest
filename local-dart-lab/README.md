# Ticket kiosk · Dart 3

In this directory run `dart main.dart "55TTR?"` and expect `2 0 4 0 1`. Run `dart test.dart` for automated checks. No package downloads are needed.

Enter one printable ASCII token. Start with zero credit and three tickets. Commands 1 and 5 deposit credits up to ten. Reject a deposit in full if it would cross ten. T spends three credits for one ticket. Reject a purchase if credit or stock is insufficient. R refunds all credit. Other characters count as invalid.

Read the report as sales, balance, refunds, rejected commands and invalid characters. Every accepted credit should remain in the balance, pay for a ticket or be refunded.

Try adding an immutable receipt after each command. Check the receipts against the original report and keep all tests passing.
