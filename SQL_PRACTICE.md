# CodeQuest · SQL

## SQL mastery checklist and THREADLY sales audit

### Start with the rows

Open the dataset viewer on a lesson or coding mission. Follow one order from customers to orders, items, products and returns. The price column on products describes today. The unit_price on items describes the sale. Read both before calculating revenue.

### Run and submit

Predict using dataset A. A read exercise accepts one SQLite query. Leave input blank for A or enter B or C. In a write exercise use Edit A, Edit B or Edit C. The inventory snapshot is rebuilt every run. Submit checks all three cases. Use ORDER BY whenever rows must appear in a particular order.

### Chapters 1–4 · Establish the grain

State what each output row means. Distinguish missing values from zero. Calculate a mean with pencil and paper. On A, the four student scores sum to 310 and average 77.5. Explain why a grouped mean can change when group sizes differ.

### Chapters 5–8 · Connect tables

Work out order 11 on A manually. Two Dune units at 850 and one Loom at 499 give 2199. A returned Dune unit reduces net sales to 1349. Match on both line keys. Test the same report on C where no returns exist.

### Chapters 9–11 · Explain the window

Draw the rows for one partition. Predict which rows a frame includes at the first, second and last observations. Compare ROW_NUMBER, RANK and DENSE_RANK using the two products at 499.

### Chapters 12–14 · Change and inspect

Preview the WHERE predicate before editing. Check balance conservation during transfer and show that a failed withdrawal leaves the source unchanged. Use Workshop to inspect schema constraints and compare query plans on the same input.

### Chapters 15–16 · Reconcile

Open Workshop and choose THREADLY SQL sales audit. Run main.py with blank input to verify the worked solution. Write report.sql and enter CHECK to assess your version. The exported folder also runs offline with Python 3 and SQLite.

### Scope

The labs focus on SQLite. Schema creation, triggers, views, indexes and plans use the project. Output grading checks results and final inventory, so demonstrate the requested method separately. Practice deployment, concurrent writers and engine-specific administration outside the core path.

## SQL · 50 independent challenges

### 1 · Catalog count

List the number of rows in products. Dataset A has six.

### 2 · Name length

List all four-character product names alphabetically. Check that Dune appears on A.

### 3 · Price tie

List all products sharing the minimum price. A includes both Loom and Pearl.

### 4 · Small page

Return IDs in positions three through five in name order. Check for a short page on C.

### 5 · Catalog capital

Compute current price times stock for Dune on A. Expect 5394.

### 6 · Stock status

Show sold out for zero and available otherwise. A has two sold-out products.

### 7 · Prefix search

Find names starting with the letter T. Verify Tide appears on A.

### 8 · Ordered aliases

Sort by a calculated double price and break ties by product ID.

### 9 · Score threshold

Find students scoring exactly 80. Compare the names in A and B.

### 10 · Nullable cities

Count customers without a city. Confirm one in A.

### 11 · Distinct teams

Count distinct teams in A and B. Expect two and three.

### 12 · Team spread

Find maximum minus minimum by team. A red has a spread of 15.

### 13 · Average check

Compare the unweighted average of team averages with the overall mean on B.

### 14 · Low inventory

Count products with stock below three by category. Include categories with zero qualifying products.

### 15 · Conditional pivot

Return paid, pending and cancelled counts on one row. A gives 4, 1 and 1.

### 16 · Referral links

List the direct referrals of Asha on A. Verify Dev and Mira.

### 17 · Unmatched parent

Return customers without orders. A includes Noor.

### 18 · No paid activity

List customers with orders but no paid order. Verify Mira on A.

### 19 · Price drift

List products sold below current price at least once. Check Dune and Loom on A.

### 20 · Net units

Verify order 11 kept one Dune and one Loom on A.

### 21 · Missing categories

Find categories with no paid sales in A. Compare with B after adding Rose.

### 22 · Pairs of peers

List unique pairs of customers sharing a non-null city, without self matches.

### 23 · Revenue by city

Group gross paid sales by city. Give missing cities an explicit label.

### 24 · Zero coverage

Show every product with paid order count, including products with no sales.

### 25 · Cardinality audit

Count lines and orders separately after joining paid orders. Explain why the counts differ.

### 26 · Union check

Compare UNION and UNION ALL for customer and student names on A.

### 27 · Retention

List customers paying in both January and February. Verify whether the result is empty on A.

### 28 · Time span

Find days between the first and last paid purchase for Asha on A. Expect nine.

### 29 · Monthly totals

Group sales by YYYY-MM. Include an empty March for dataset A.

### 30 · Weekend orders

Return Saturday and Sunday orders using weekday codes 6 and 0.

### 31 · Calendar series

Generate the first seven days of January 2026 with zero-filled daily order counts.

### 32 · Referral depth

Find the longest referral path on A. Count edges rather than nodes.

### 33 · Second sale

Return the first two paid orders of each customer in purchase order.

### 34 · Gapless ranks

Rank distinct price levels. Verify the two products at 499 share a rank.

### 35 · Tie breaker

Choose the lowest product ID within each tied stock level.

### 36 · Previous paid day

Calculate days since the previous paid order for each buyer. First observations are NULL.

### 37 · Cumulative sales

Show running paid revenue by date. The final gross amount on A is 6646.

### 38 · Moving mean

Compute the two-order trailing mean of gross order totals using day and order ID.

### 39 · Weighted price

Compute paid gross divided by total units sold before refunds. Explain why averaging prices can differ.

### 40 · Returns share

Calculate refund value as a percentage of gross sales. Dataset C has zero returns.

### 41 · Safe insert

In Edit A add size XL with zero. Verify the next fresh run has no XL.

### 42 · Atomic deduction

Deduct three S only if available. Compare Edit A and Edit C.

### 43 · Transaction reversal

Delete inventory inside a transaction and roll back. Compare the original balances.

### 44 · Partial rollback

Update S, create a savepoint, delete L and roll back only the deletion.

### 45 · Transfer audit

Move one unit from M to L only when possible. Verify the sum is unchanged on all three fixtures.

### 46 · Constraint evidence

In the project, attempt to return more units than sold. Verify the trigger refuses the write.

### 47 · Index comparison

Run the project with and without the status and date index. Record the plan and result rows.

### 48 · Cursor paging

Fetch three products then continue from the last price and ID. Check that ties are neither lost nor duplicated.

### 49 · Customer reconciliation

Rebuild net revenue by customer. Cross-check the sum against the product-level report on A, B and C.

### 50 · Independent rebuild

Implement report.sql from an empty file. Pass all three datasets and explain how an unmatched return affects revenue.

## SQL · project briefs and assessments

### Guided 01 · Results register

Read students. Add pass and distinction labels at 70 and 90 respectively. Sort by score descending then name. Verify 70 passes and 95 earns distinction on A. Add team summaries.

### Guided 02 · Catalog browser

List available products, compute a display code and paginate by price and ID. Carry the last tuple into the next query. Check that both tied 499 products appear exactly once.

### Guided 03 · Customer directory

Join customers to their referrers. Retain customers with no referrer. Add a count of direct referrals per person and confirm every person appears once.

### Guided 04 · Order ledger

Combine orders with items. Multiply quantity by historical unit price and aggregate per order. Check that order 11 on A totals 2199 before refunds. Label unpaid rows.

### Guided 05 · Returns desk

Join returns on the two line keys. Show sold, returned and retained units. Verify zero refunds for dataset C. Add a test for an excessive return in Workshop.

### Guided 06 · Calendar report

Build a recursive calendar from January through March. Count orders by status in every month. Validate the total against a separate COUNT and verify March is empty on A.

### Guided 07 · Demand forecast

Calculate kept units by product from paid orders. Compare with current stock and produce replenishment quantities. Test a product with zero stock and one with no sales. State the forecast assumptions.

### Guided 08 · Warehouse transfer

Write a guarded transaction moving S to L. Verify before and after totals and simulate a shortage. Add a savepoint for an optional adjustment and roll back only that part.

### Guided 09 · Schema workshop

In the exported schema add a suppliers table, a unique name and a product reference. Insert two suppliers. Verify an invalid reference fails and that an unassigned product still appears in the catalog.

### Guided 10 · Plan investigation

Use the project plan output to identify a scan and sort. Compare the supplied index with one beginning with day. Preserve the result set. Describe the storage and write costs of both indexes.

### Checkpoint 1 · Data accuracy

Create a catalog summary with stock counts, missing values, tie-safe order and a range filter. Award five points per feature after checking a second dataset.

### Checkpoint 2 · Join accuracy

Build a customer report with paid order count, gross value, refunds and net. Award five points each for retaining nonbuyers, correct grain, correct price basis and independent reconciliation.

### Checkpoint 3 · State changes

Compare three inventory fixtures. Award five points each for guarded writes, conservation, a working rollback and a rejected constraint violation.

### Final 1 · THREADLY sales audit

Edit report.sql and run CHECK in Workshop. Reconcile revenue by two independent dimensions. Explain the effect of excluding cancelled orders and show how a composite index changes the query plan.

### Final 2 · Library circulation

Create books, copies, members and loans in a new local SQLite project. Enforce unique active loans per copy. Test checkout, failed double checkout, return and overdue reports with a fixed date.

### Final 3 · Student progress

Design students, modules and attempts. Rank each student’s best score per module, report unfinished modules and list progress by month. Include ties, a repeated attempt and a student without activity.

### Final scoring

Assign 20 points each for schema integrity, correct results, edge cases, transaction safety and a reproducible explanation of the query plan. Aim for 85 or above and fix incorrect totals before proceeding.

## SQL · quick reference

### Table map

students stands alone. customers.referrer points back to customers.id. orders.customer_id refers to customers.id. items.order_id links to orders.id and items.product_id to products.id. returns references both item keys. inventory is a separate size practice table.

### Result format

Use a spaced vertical bar between columns, a new line between rows and NULL for missing values. The report omits headings. A query matching no rows yields empty output.

### Read order

Start with FROM and JOIN, retain rows with WHERE, summarize using GROUP BY, retain groups with HAVING and calculate window values. Use an outer query to filter a window result. Add ORDER BY before LIMIT.

### NULL

Test with IS NULL. COUNT(*) counts rows and COUNT(column) skips null values. COALESCE supplies a fallback. NULLIF protects a zero denominator. Use a real numerator to avoid integer truncation.

### Joins

For a left join keep required child filters inside ON to preserve unmatched parents. Count a child key to get zero. Compare COUNT(*) with COUNT(DISTINCT order_id) to detect extra detail rows.

### Windows

PARTITION BY resets a calculation. ORDER BY inside OVER defines the sequence. ROWS counts positions and RANGE includes peers. The final ORDER BY is still needed to guarantee presentation order.

### Transactions

Use BEGIN and COMMIT to complete a group or ROLLBACK to reverse it. SAVEPOINT marks an intermediate state. An inventory SKU must be unique. Its integer qty must stay between 0 and 100. Edit mode prints the final snapshot.

### Index plans

Run EXPLAIN QUERY PLAN in the project. Compare the same query and inputs before and after a change. A small fixture can illustrate a plan without proving a measurable production speedup.

## Database schema

```sql
CREATE TABLE students(name TEXT,score INTEGER,team TEXT);
CREATE TABLE customers(id INTEGER PRIMARY KEY,name TEXT NOT NULL,city TEXT,referrer INTEGER REFERENCES customers);
CREATE TABLE products(id INTEGER PRIMARY KEY,name TEXT NOT NULL,category TEXT,price INTEGER CHECK(price>=0),stock INTEGER CHECK(stock>=0));
CREATE TABLE orders(id INTEGER PRIMARY KEY,customer_id INTEGER REFERENCES customers,day TEXT NOT NULL,status TEXT NOT NULL);
CREATE TABLE items(order_id INTEGER REFERENCES orders,product_id INTEGER REFERENCES products,qty INTEGER CHECK(qty>0),unit_price INTEGER CHECK(unit_price>=0),PRIMARY KEY(order_id,product_id));
CREATE TABLE returns(order_id INTEGER,product_id INTEGER,qty INTEGER CHECK(qty>0),PRIMARY KEY(order_id,product_id),FOREIGN KEY(order_id,product_id) REFERENCES items);
CREATE TABLE inventory(sku TEXT PRIMARY KEY NOT NULL,qty INTEGER NOT NULL CHECK(typeof(qty)='integer' AND qty BETWEEN 0 AND 100));
```
