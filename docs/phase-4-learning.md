# Learning checks and revision scheduling

## Python exercise requirements

An exercise in `content/coding.json` can have an optional `constraints` object.
Omit it to keep output-only grading. For example, `py-loop` has these rules.

```json
{
  "constraints": {
    "require": ["for"],
    "forbid_builtins": ["sum"]
  }
}
```

| Field | Meaning |
|---|---|
| `require` | Array of required constructs. Supports `if`, `for`, `while`, `try`, `with`, `yield`, and `recursion`. All must be present. |
| `function` | Name of a required function definition, such as `cube`. |
| `method` | A class and method name, such as `Wallet.deposit`. |
| `forbid_builtins` | Array of names. Checks direct calls such as `sum(x)` and `builtins.sum(x)`. |

The ten examples are `py-if`, `py-loop`, `py-functions`, `py-lists`,
`py-errors`, `py-oop`, `py-recursion`, `py-backtrack`, `py-files`, and
`py-generator`. Existing lesson and exercise IDs stay the same.

Run still uses custom input. Submit checks outputs first, then checks the
Python syntax tree before awarding credit. The mission displays each
requirement. A passing output count can accompany a wrong answer if the
feedback identifies a missing construct. Earlier credit is preserved.

Comments and string contents do not count. Comprehensions satisfy `for`,
conditional expressions satisfy `if`, and `yield from` satisfies `yield`.
Recursion means a direct call to the function's own name in its body. These
checks cannot establish reachability, actual algorithm use, indirect
recursion, aliases or whether a built-in name has been shadowed. They are
teaching aids and provide no execution protection.

## HTML and CSS

The HTML Attributes check validates label targets, local fragments, table
header references, selected ARIA references and image alt attributes.
An empty alt value is allowed for a decorative image. CSS checks cover
bracket order, missing selector names, attribute syntax, empty groups and
misplaced combinators in the course subset. Existing structure, property
and ordered report comparisons still apply.

The checker reads source without fetching resources. It cannot determine
visual layout, the computed cascade, script behavior or screen-reader output.
It assumes a complete exercise fragment with local targets. Valid syntax
outside the taught subset and equivalent alternative solutions can fail.

## Flashcards

Open **Revision & quizzes → Flashcards**, reveal a card, then rate your recall.
**Again** resets the streak and leaves it due today. **Hard**, **Good** and
**Easy** correspond to SM-2 grades 3, 4 and 5. The first two successful
intervals are one and six days. Later intervals use the previous interval
times the ease factor, rounded to days and capped at 3,650 days. Ease starts
at 2.5 and cannot fall below 1.3. Future cards can be reset with Again.
**Due today** includes overdue cards. Unseen cards stay in Flashcards.
Quiz scores remain session-only and reviews do not award lesson XP.

The server adds `revision_cards` to the existing SQLite database. Dates
use the computer's local calendar. At startup, older browser mastery flags
are imported from `cq-revision-known` on the current browser and origin.
Known cards start at one day and other saved cards are due immediately.
The import preserves any existing database rows. The browser clears its
old key only after the server confirms the import. A failed import leaves
the original copy for retry. Use the same browser profile, host and port
as before to migrate an old profile.

SQLite backups include the table. **Export revision** downloads a JSON
snapshot with the format identifier `codequest-revision-v1`, the date and
the saved card rows. This is a revision-only export. Combined profile
export and import are scheduled for Phase 5.

## Offline mentor

The deterministic search normalizes common word endings, synonyms and
phrases such as “breadth-first search”. It filters simple negated clauses,
keeps requests such as “I do not understand recursion”, and asks for a
language when several language-specific explanations fit. Its vocabulary
is limited to the local knowledge bank. Complex negation and ambiguous
requests can still be misread. No model or network is needed for retrieval.

## Windows 11 verification

The baseline passed 2 revision tests, 8 mentor tests and 33 Windows smoke
tests. The following checks used Python 3.13 and temporary SQLite profiles.

| Check | Result |
|---|---|
| `py -3.13 -B -X utf8 tests/run_all.py --windows-smoke` | 19 Windows tests and 14 existing integrations passed before and after the changes |
| Discovery for content, curriculum, structure, progress, revision, mentor, learning, elite and roadmap tests | 71 passed |
| Selected Part 23 and 24 grading, Workshop HTTP, report, mutation and capstone checks | 10 passed |
| Windows submission of all 10 constrained solutions | 33 output cases passed and all ten earned credit |
| `py-loop` shortcut using `sum` | Matched 5 outputs and earned no credit |
| HTML and CSS reference checks | 162 HTML and 150 CSS cases passed directly and through the Windows runner. Two initial HTML timeouts passed on a complete rerun |
| Node regression scripts | 16 passed, including real Chrome via Node Playwright at desktop and 360 px |
| SQLite upgrade, reimport, stale writes and backup restore | Passed with a disposable legacy database |

The desktop prompt was simulated for fixed reference programs. The browser
test used the real local server, a temporary browser profile and a JSON
download. No personal profile was opened. Linux, Windows 10 and the entire
historical suite were not verified in this phase.
