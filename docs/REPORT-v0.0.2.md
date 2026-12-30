# Conformance report, v0.0.2

30 December 2026, Python 3.14 on Linux. Contract: [Revision 3](../NICK-Architecture-Contract-v0.0.2.md). Run again: `tests/run_all.sh`.

| Check | Result |
|---|---|
| Module tests | all pass |
| Acceptance cases A01 to A13 | all pass; A07 now lists `count` among the expected stages |
| Acceptance cases B01 to B08 | all pass |
| B09, old programs keep their meaning | 15,000 random v0.0.1 programs, made and evaluated by the v0.0.1 test code, give the same values, overflow places and texts; both v0.0.1 examples give the same instructions |
| Random v0.0.2 programs | 43,000 (seeds 1 to 9) agree with an evaluator and a grammar recognizer written separately from the compiler; 9,768 calls reached a hole |

The B09 run needs the v0.0.1 test code: check out commit ede5219 and let its `tests/differential.py` import this compiler, without the part that breaks programs on purpose, because v0.0.2 accepts some of those.

**Who wrote what.** Contract text, parser, session, help and tests: Claude. Lexer, names, types, graph, lowering, runner and arithmetic: changed by Dory, a 4B model on a PS4 and a laptop, from instructions that named the lines. Five of these seven passed at the first new answer. The printer: Dory failed ten times (mostly because she rewrote parts that were right), Claude finished it.

**Not covered.** Python versions other than 3.14. The evaluator and the compiler share the reading of the contract by one author.
