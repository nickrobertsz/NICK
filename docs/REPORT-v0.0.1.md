# Conformance report, NICK v0.0.1 (30 December 2026)

**Compiler revision:** `a00b2e3c89f4c854ae040a5009f173ab3b3c30c9`. Later commits up to this report change only documentation.
**Environment:** Python 3.14.10, Linux x86-64, standard library only, no build step.
**Command:** `unshare -rn tests/run_all.sh 40000 11` (`unshare -rn` removes the network, so no model can be reached; the script also runs without it).

## Contract cases

`tests/acceptance.py`, on the real parser, checker, instruction stream and runner. The stream goes through JSON before it runs.

| Cases | Outcome |
|---|---|
| A01, A02, A03, A04, A05, A06, A07, A08, A09, A10, A11, A12, A13 | all pass |
| Unrun or failed | none |

More checks, all passing: 16 module tests; X1 to X8 (missing, foreign and stale requests, injected replacements, batches of repairs, edits that must keep precedence, proposals, several blockers, very deep programs, malformed requests, runner limits); 40,000 random programs with 160,000 runs (28,286 of them overflows, with the failing operation compared) against a separately written evaluator, each also printed, parsed and compiled again; 120,000 mutated programs against a separate recognizer of the contract's grammar.

These are tests, not a proof.

## Choices where the contract leaves room

- A parameter may have the name of a function: function names are not values, so this is not shadowing.
- Integer literals may have leading zeros. Whitespace is space, tab, CR and LF.
- After a syntax error the parser reports that error and the unknown stages before it, not later errors. After an unknown stage its bracket is skipped until the repair is checked.
- All text outside the grammar has the code `UNSUPPORTED_SYNTAX`.
- Stages in the lambda of stage 2 are named `compute/stage/2/stage/1`; stages in brackets count in source order.
- A duration value is `{"count": 5, "unit": "ms"}`; a plain number is refused.
- E, R and D numbers are never reused in a session. The definition id follows the function name, so a renamed function is a new definition.
- A publication that changes the meaning makes all earlier evidence stale (allowed by section 05). Changing only the layout or variable names keeps it.
- Instructions carry local expression ids, not source positions, so that A11 holds; the graph maps ids to positions.

No deviations from sections 02 to 06 are known.

## Who wrote it

Six Dory agents (4B model), three on the PS4 and three on the laptop, 23:21 to 00:28. Each machine serves one sequence, so two agents worked at a time. PS4: 37 attempts, 63,819 tokens. Laptop: 44 attempts, 52,970 tokens.

| Agent | Files | Attempts |
|---|---|---|
| PS4 Dory 1 | lexer, parser | 4, 12 (finished by Claude) |
| PS4 Dory 2 | names, checktypes | 5, 9 |
| PS4 Dory 3 | arith, values, runner | 1, 1, 5 |
| Laptop Dory 1 | graph, printer, store | 6, 8, 7 |
| Laptop Dory 2 | lower, compiler | 5, 1 |
| Laptop Dory 3 | repairs, edits, evidence, gate | 6, 6, 4, 1 |

By `git blame`, Dory wrote 891 of the 1,304 lines in `nick/` (68 %). That overstates her independence: only arith, values, gate and compiler passed at the first attempt. Most other modules needed written advice from Claude, which often contained the corrected code. Claude wrote the interfaces, tests, session, command line, the last parser repair and the fixes after the review (compiler, runner, printer).
