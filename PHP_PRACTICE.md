# PHP practice · Part 38

## PHP · THREADLY returns

### First run

Begin with Variables and arithmetic. Trace the examples, then use the coding lab. Most new starters already read $x. Keep the opening PHP tag and replace the echo. The grader uses PHP CLI with extensions from php.ini disabled.

### Zero is a value

The string "0" is false in a boolean condition. Use === false when checking strpos, because zero is also the position of the first character. For named keys use array_key_exists if a stored null is meaningful.

### Form to receipt

Read the form field as a string, check its format and calculate the refund using your own server-side prices. Escape customer text when rendering it into HTML. Run the separate local-php-lab to see the form and its receipt.

### Return rules

Each order contains two T shirts at 49900 paise each and one C cap at 29900. Separate rows with commas. Use T or C followed by a colon and one digit from 1 to 9. Empty fields are invalid. A valid request above the remaining quantity is rejected in full.

### Worked audit

T:1,T:2,C:1,X:5 refunds one shirt and one cap. The second request exceeds the remaining shirt quantity. The last product code is invalid. The report is 79800 2 1 1.

### Test the balance

Add the refund to the value of all remaining units. The sum should always be 129700 paise. Check that accepted, rejected and invalid row counts add up to the total number of fields.

## PHP · 24 challenges

### Numbers

1. Pad a receipt number to four digits.  2. Convert paise to an exact price.  3. Split a quantity into cartons of six.  4. Check a return window with inclusive endpoints.

### Strings

5. Keep zero as a valid quantity.  6. Locate an initial letter at offset zero.  7. Preserve trailing fields.  8. Normalize an ASCII product code.

### Arrays

9. Count distinct colours.  10. Group products by size.  11. Filter unavailable items while preserving keys.  12. Calculate the cheapest available price.

### Functions

13. Build a variadic total.  14. Create a closure counting requests.  15. Generate rows with yield.  16. Implement two fee strategies.

### Web

17. Reject an array where a string is expected.  18. Display an ampersand in HTML text.  19. Encode a product query using RFC 3986.  20. Reject JSON with a quoted quantity.

### Returns

21. List rejected row numbers.  22. Explain a partially filled order.  23. Compare two independent orders.  24. Render a receipt with a remaining-balance check.

## PHP · Project assessments

### Checkpoint 1 · Price label

Format 0, 7 and 105 paise with exactly two fractional digits. Keep all amounts as integers.

### Checkpoint 2 · Catalogue

Store the price and quantity of three products. Distinguish an unknown code from a free product.

### Checkpoint 3 · Request parser

Validate T:1, C:9, T:01 and an empty row. Print the code and quantity only for valid fields.

### Final 1 · Returns audit

Finish the THREADLY exercise. Explain the difference between an oversized request and an invalid quantity. Test a rejected request followed by a smaller valid one.

### Final 2 · Local receipt

Extend the local PHP form to list the original row numbers. Keep the report totals unchanged. Test the form with a literal less-than sign and a valid return.

### Self-assessment

Award four points for output, two for edge cases, two for explaining validation and two for readable functions. Resolve failing tests before moving on.
