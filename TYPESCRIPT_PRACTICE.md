# CodeQuest · TypeScript

## TypeScript mastery checklist and THREADLY inventory

### Before starting

Finish the JavaScript fundamentals first. Use Node and TypeScript 5.9.3 with tsc on PATH. CodeQuest uses strict checking, CommonJS output and the ES2020 library. Keep input and output wrappers in the new labs. Type one JSON value as input.

### Work through each lesson

Read the type of x, predict the example, then solve without copying. Try a deliberately incompatible value and read the file position and error code. Explain whether each problem appears at compilation or runtime. The first two original labs have their own text input formats.

### Checkpoint 1 · Chapters 1–4

Convert an unknown record into a tagged result. Explain a missing field, an explicit null and a falsy zero. Add an invalid assignment and identify the compiler message.

### Checkpoint 2 · Chapters 5–10

Build a reusable getter with keyof. Write a generic class, a mapped type and two negative type tests. Explain why Pick and readonly alone do not remove or freeze runtime fields.

### Checkpoint 3 · Chapters 11–14

Combine typed promises, validate external values and return explicit failure records. Compare two simulated searches finishing out of order. Split one function and its types into separate files.

### Final · Chapter 15

Choose THREADLY TypeScript inventory in Workshop. Run main.ts with empty input for the reference checks. Read model.ts and checks.ts before implementing practice.ts. Change the import in main.ts to ./practice and rerun. Use sample.txt for a command stream.

### Assess progress

Use the three linked resources for a quick reference, 50 independent challenges and 16 project briefs. Explain each solution and rebuild a week later. Automated results check emitted behavior. Human review is still needed for the requested design and type discipline.

## TypeScript · 50 independent challenges

### 1 · Literal modes

Allow only light and dark. Add an expected type error for blue.

### 2 · Safe quantity

Parse an unknown value and accept integers 1 to 5 only. Reject the text "2".

### 3 · Tuple reversal

Reverse a [string, number, boolean] tuple and retain the exact reversed type.

### 4 · Zero default

Replace a missing discount with 10. Show that zero remains zero.

### 5 · Exhaustive traffic light

Add amber to a two-state switch. Verify the never check fails until amber is handled.

### 6 · Typed sum

Accept readonly numbers and return zero for an empty list. Verify push fails to compile.

### 7 · Default separator

Write a join helper. Use a comma by default and preserve a supplied empty separator.

### 8 · Optional callback

Report an error through a callback when provided. Calling without a listener must remain valid.

### 9 · Rest minimum

Require at least one numeric argument. Prove a zero-argument call fails to compile.

### 10 · Two-step pipeline

Compose a number-to-string function and a string-to-boolean function. Reject reversed composition.

### 11 · Generic head

Return the first element or undefined. Demonstrate precise inference for strings and numbers.

### 12 · Keyed access

Implement get with keyof. Test a valid name and an invalid nickname.

### 13 · Pair map

Map only the second half of a pair while preserving the first type.

### 14 · Nonempty tuple

Model a list with a required head and arbitrary tail. Reject an empty assignment.

### 15 · Longest label

Constrain a generic to length-bearing values. Keep the first argument on ties.

### 16 · Public projection

Project id and title from a larger record. Confirm JSON excludes internal notes.

### 17 · Required settings

Apply defaults to a Partial configuration. Reject an incomplete Required result.

### 18 · No mutation

Copy one nested field and verify the original value survives.

### 19 · Tagged response

Handle pending, success and failure. Ensure adding cancelled triggers an exhaustiveness check.

### 20 · Typed dictionary

Define a price per size. Remove one size and observe the missing-key diagnostic.

### 21 · Predicate audit

Write a string guard. Test null, false, 0, empty text and an array.

### 22 · Exact decimals

Parse 0.05 and 2.5 as paise. Reject 0.001.

### 23 · Version migration

Upgrade old names to labels without modifying the stored record.

### 24 · Safe raw list

Parse unknown JSON as an array of positive integers. Reject a mixed array.

### 25 · Optional access

Read an optional nested contact email. Return null on absence and preserve empty strings.

### 26 · Stack class

Make a generic stack with private storage. Pop on empty must return undefined.

### 27 · Custom iterator

Expose a countdown iterable. Verify two passes each start at the same value.

### 28 · Factory policy

Reject blank names in a factory with a private constructor.

### 29 · Strategy registry

Map three operations to compatible functions. Confirm omitting one key fails.

### 30 · Typed event bus

Bind the payload type to the event name. A count listener must reject a string.

### 31 · Immutable flags

Generate a boolean toggle type from all fields of a model and test an omitted flag.

### 32 · Key renaming

Turn first and last into getFirst and getLast. Provide actual runtime getters.

### 33 · Unpack arrays

Infer the item type of readonly arrays and fall back to never for nonarrays.

### 34 · Union filter

Keep only string members of a union. Verify a number assignment fails.

### 35 · Branded currency

Separate paise from rupees. Require a conversion at the payment boundary.

### 36 · Parallel lookups

Resolve a name and price together. Check the tuple retains string and number positions.

### 37 · Failure details

Run three promises with one rejection. Report its original index.

### 38 · Bounded queue

Run five delayed tasks in batches of two. Confirm no more than two run concurrently.

### 39 · Timeout policy

Represent a timeout as a tagged result. Demonstrate the delayed success cannot replace it.

### 40 · Latest result

Issue two searches and finish the first last. Display only the second result.

### 41 · Module extraction

Move parsing into parse.ts. Import the model with import type and inspect the emitted JavaScript.

### 42 · Declaration audit

Describe a small JavaScript helper in a declaration file. Test the declaration against its real output.

### 43 · Strict indexing

Compile with noUncheckedIndexedAccess. Handle an out-of-range index without a non-null assertion.

### 44 · Interface substitution

Replace a real clock with a fixed clock and prove elapsed time is deterministic.

### 45 · Diagnostic regression

Add three @ts-expect-error tests. Make one line valid and observe the unused directive.

### 46 · Stock boundary

Start at zero. Accept five and reject the sixth without changing the snapshot.

### 47 · Duplicate delivery

Replay a command with a normalized ID. Apply it only once across all sizes.

### 48 · Invalid retry

Submit an excessive withdrawal then correct it using the same ID. Accept the correction.

### 49 · Reconciliation

Compare two size snapshots and report additions and removals in deterministic order.

### 50 · Independent rebuild

Implement the ledger from model.ts alone. Pass the checks and add five cases of your own.

## TypeScript · project briefs and assessments

### Guided 01 · Grade report

Define a readonly mark list. Check 0–100, derive mean and count passes at 40. For [30,40,80] verify mean 50 and two passes. Model an empty mean as null.

### Guided 02 · Size advisor

Use a literal size union and a Record of chest intervals. Validate centimetres, then match 90 to S, 95 to M and 100 to L using ranges 86–91, 92–97 and 98–103. Report out-of-range values.

### Guided 03 · Address book

Define Contact and a public Pick. Insert by ID and apply a Partial patch. Verify the serialized public record omits the private note and that missing updates preserve the old name.

### Guided 04 · Typed quiz

Use a tuple of three choices and a 0, 1 or 2 answer union. Score submitted choices. Test a perfect run, an incomplete attempt and an invalid index.

### Guided 05 · Generic queue

Create Queue<T> with private items, enqueue and dequeue. Handle undefined on empty. Test FIFO order and reject the wrong element type at compile time.

### Guided 06 · Price calculator

Parse rupee strings into branded paise. Multiply by quantities and apply one delivery policy to the subtotal. Verify 0.10 plus 0.20 gives exactly 30 paise.

### Guided 07 · Event log

Define a tagged union for open, update and close. Reject updates after close. Add an exhaustive switch and a replay test with a duplicate event.

### Guided 08 · Async dashboard

Run three typed data sources with one rejected promise. Keep the two successful values, report the failed source and allow a deterministic retry with a fake provider.

### Guided 09 · Settings importer

Read unknown JSON and support two versions. Convert to Required settings and reject unknown versions. Verify a stored false flag survives normalization.

### Guided 10 · Catalog modules

Split data, validation and search into modules. Compile with strict checking. Filter by size then rank by price. Test ties, missing sizes and no mutation of source data.

### Checkpoint 1 · Function contracts

Build a numeric receipt formatter. Award five points each for valid input checks, precise signatures, correct rounding and four independently specified cases.

### Checkpoint 2 · Reusable components

Build a generic record index. Award five points each for safe keys, duplicate handling, absent keys and compile-time misuse tests.

### Checkpoint 3 · Failure handling

Implement a versioned async loader. Award five points each for an unknown boundary, typed outcomes, recovery and stale-result protection.

### Final 1 · THREADLY inventory

Build practice.ts using model.ts and checks.ts. Handle stock caps, size isolation, normalized IDs and failed retries. Export, compile and demonstrate both successful and rejected commands.

### Final 2 · Course planner

Use typed course IDs, prerequisite edges and enrollment events. Reject missing prerequisites and cycles. Restore a versioned record, test a failed import and produce a deterministic study order.

### Final 3 · Library service

Separate book and loan modules. Validate commands, reject double lending, support idempotent returns and run asynchronous availability checks. Demonstrate replay of a saved event log.

### Final rubric

For each final assign 20 points each for model precision, input validation, state correctness, failure handling and reproducible tests. Aim for at least 85. Correct every case of lost or duplicated records.

## TypeScript · quick reference

### Inference

let n = 1 infers number. const n = 1 keeps the literal. Use a union for a finite set of states, a tuple for fixed positions and readonly arrays for nonmutating callers.

### Narrowing

Start external values at unknown. Check null first, then typeof, Array.isArray, in or a trusted predicate. Prefer explicit validation to unsupported assertions. A never assignment can check exhaustiveness.

### Reusable types

T connects positions. K extends keyof T restricts keys. T[K] reads the corresponding type. Partial makes fields optional, Required removes optional markers and Record maps keys to values.

### Type transformations

Pick selects keys. Omit excludes them. A mapped type visits keys with in. A conditional type uses T extends U ? A : B. Infer captures a matched type. These operations create no runtime data.

### Promises and modules

Promise<T> describes the eventual value. Awaited<T> describes the result of awaiting. Use import type for types and normal imports for values. A declaration file cannot install an implementation.

### Compiler diagnostics

TS2322 means an assignment is incompatible. TS2339 means the requested member is unavailable. TS18046 means a value is unknown. First inspect the inferred type, then add evidence or fix the contract.

### Project setup

Run tsc --version, then tsc -p . from the extracted project folder. Use node out/main.js < sample.txt in a POSIX shell. Workshop compiles root main.ts and imported modules using fixed options. It ignores project tsconfig files.
