# Authoring test 1: can a 4B model write NICK?

Fixed before the first run. The model is Dory (4B), once on a PS4 and once on a laptop; the two use different engines, so they are two samples, not a repetition.

- 30 tasks (`tasks.py`): 20 functions to write, 6 refused programs to correct, 4 tasks with a missing decision where the right answer is a hole.
- The model gets `PRIMER.md` (grammar, rules, 4 examples; no example is a task) and one task. Temperature 0, no thinking, at most 4 answers.
- After a refusal it gets the real diagnostics and repair ids of the agent session. After a wrong result it gets one failing input (counted as a test hint).
- Control: the same 20 functions in Python with a one-line instruction, same limits, same tests. The model knows Python from training and has never seen NICK, so this shows the distance, not which language is better.
- Counted: solved at the first answer, solved without a test hint, solved within 4 answers, use of `apply`, tokens in and out.
- Target: NICK is usable by this model when at least 80 % of the 20 functions are solved within 4 answers on each machine. Holes: a guess instead of a hole counts as a failure.

# Authoring test 2: do the help texts work?

Fixed before its first run. Test 1 showed that the model repeats a refused program when the finding only says `expected ">"`. `nick/help.py` now adds one sentence per finding. The language, primer, model, limits and scoring are unchanged.

- 24 new tasks (`tasks2.py`): 20 functions and 4 missing decisions. They are of the same kinds as test 1, because the help texts were written after reading its failures.
- Every task runs on each machine without the help (`2`) and with it (`2h`). First answers must be equal, since help only appears after a refusal.
- Question: does the help raise the number of functions solved within 4 answers? Target as before: 80 % on each machine.

# Authoring test 3: does v0.0.2 help its author?

Fixed before its first run. Compiler and primer are v0.0.2; the primer of tests 1 and 2 is kept as `PRIMER-v0.0.1.md`. Tests 1 and 2 cannot be repeated with the new compiler; use commit ede5219 for that.

- **3a:** the 24 tasks of test 2, unchanged, with help. Compared with `2h`. Two things changed besides the language: the primer, and four help texts that were improved after test 2.
- **3b:** 12 new tasks (`tasks3.py`) for the new forms: 8 functions and 4 decisions where only one value is missing. No comparison with v0.0.1. Reported besides: does the hole stand inside the expression, and is the rest correct?
- Target as before: 80 % of the functions within 4 answers on each machine.

# Authoring test 4: what happens in a larger module?

Fixed before its first run. Compiler and primer are v0.0.2, unchanged. So far every program had one function.

- 10 jobs (`tasks4.py`), each once in a module of 4 functions and once in one of 12: 6 changes of one function, 4 refused modules with 1 to 3 misspelled stages, all of which `apply` can repair.
- The model answers with the complete module, or with `apply`. Afterwards every function of the module is run, not only the one in question: a lost or damaged neighbour is a failure.
- Questions: does the larger module lower the number of solved jobs? Does the model use `apply` when rewriting costs three times as much? What does a change of one line cost in tokens?
- Target: 80 % of the 20 tasks within 4 answers on each machine.

# Results of tests 1 and 2, 30 December 2026

Raw answers and compiler replies: `results/`. Table: `python3 bench/table.py`.

Functions solved, out of 20:

| | Laptop, first answer | Laptop, within 4 | PS4, first answer | PS4, within 4 |
|---|---|---|---|---|
| Test 1, NICK without help | 10 | 15 (75 %) | 10 | 17 (85 %) |
| Test 1, Python | 20 | 20 | 20 | 20 |
| Test 2, NICK without help | 6 | 12 (60 %) | 5 | 10 (50 %) |
| Test 2, NICK with help | 6 | **17 (85 %)** | 5 | **15 (75 %)** |

Within 4 includes answers that followed a test hint; the table script also gives the number without one. Test 2 is harder than test 1 on purpose (more "at most", "at least" and counting), so compare only within a test.

- **The help texts work.** Five more functions on each machine, and one more hole. The first answers were equal in all 24 pairs, so the difference comes from the help. It also saved tokens.
- **The 80 % target was met on the laptop and missed on the PS4** in test 2.
- **For this model Python is far easier**: every function at the first answer, in both runs. It knows Python from training. These tasks give no evidence for the hope that NICK reduces the total cost of a change.
- **Repairs by reference were never used.** In 12 tasks with a refused program the model rewrote the program every time, also where `apply R001` was enough. Programs this short may simply be easier to rewrite; larger ones are not tested.
- **Holes:** with help, 7 of 8 missing decisions became a hole. Where it failed, the model first tried a hole inside the expression, then dropped the condition.
- Four causes left in test 2 (list literals, missing brackets around a pipeline in two forms, `3 <= x`) got better help texts afterwards. Their effect is **not measured**.

Limits: one small model, one run per task at temperature 0, short tasks written by the author of the help texts.

# Results of test 3, 30 December 2026

Same machines, same model, same limits. Solved:

| | Laptop, first answer | Laptop, within 4 | PS4, first answer | PS4, within 4 |
|---|---|---|---|---|
| 20 functions of test 2, v0.0.1 with help (`2h`) | 6 | 17 | 5 | 15 |
| the same 20, v0.0.2 with help (`3a`) | **16** | **19** | **15** | **19** |
| 8 new functions (`3b`) | 5 | 8 | 5 | 7 |
| 4 decisions of test 2, `2h` | 2 | 3 | 2 | 4 |
| the same 4, `3a` | 2 | 2 | 3 | 3 |
| 4 decisions with one missing value (`3b`) | 2 | 3 | 4 | 4 |

- **The target of 80 % is met on both machines** in both parts: 95 % of the old functions, 100 % and 88 % of the new ones.
- **Most of the gain is in the first answer.** The usual way to write `<=`, `>=`, `==`, a negative number and a count is now correct. The 20 functions also cost 39 % fewer tokens in and 35 % fewer out, although the primer is about as long.
- **Holes inside expressions are used as intended:** 7 of the 8 new decisions kept the hole in its place with the rest around it correct.
- **Old decisions got worse: 7 of 8 before, 5 of 8 now.** Two failures are the unit conversion, where the model writes a hole as a stage, `t |> ?H001`, and repeats it; the third is a guess. The help text for the stage was misleading and was corrected afterwards; the effect is not measured.
- **New failure: a hole as an excuse.** In two functions the model wrote `x > ?H001` or `x == ?H001` for the length of the list, although the task gives it. A run then reports the hole, and the model repeats itself.
- `apply` was still never used.

Limits: as before, one small model and one run per task. Language, primer and four help texts changed together, so the gain belongs to all three.

# Results of test 4, 31 December 2026

Same machines, same model, one run. All 20 tasks were solved **at the first answer on each machine**, with every neighbouring function intact.

| | Tasks | Solved | Tokens out per task | Seconds per task, laptop | Seconds per task, PS4 |
|---|---|---|---|---|---|
| Change, module of 4 | 6 | 6 | 135 | 4.2 | 9.1 |
| Change, module of 12 | 6 | 6 | 380 | 10.2 | 18.9 |
| Repair, module of 4 | 4 | 4 | 129 | 3.7 | 10.2 |
| Repair, module of 12 | 4 | 4 | 374 | 10.2 | 21.7 |

- **The size did not hurt.** Copying 11 other functions correctly is no problem for this model. The target is met, but a test without a single failure cannot tell where the limit is: the jobs were small and named exactly.
- **`apply` was not used, again.** In the largest repairs the model wrote about 370 tokens where a line such as `apply R001 R002 R003` would have been enough. It saw the repairs and the rule each time. Offering a cheaper way is not enough for this model.
- **A change costs as much as the module is long:** 2.8 times the tokens for a module about three times as long. An answer with only the changed function would keep that constant. The language and the session do not offer this to the model yet.

Limits: the same small model at temperature 0. Both machines wrote the same number of tokens in every task, so they are hardly two samples here. The Python control was not run.

# Authoring test 4p: only the changed function, 31 December 2026

The owner approved it the same day. The model sends only the functions that it changes, and the tool puts them into the module. A function that the module does not have is refused. Same 20 tasks, same checks of every function, PS4 only, one run at temperature 0.

| | Solved | At the first answer | Tokens out per task, test 4 | Tokens out, 4p | Seconds, test 4 | Seconds, 4p |
|---|---|---|---|---|---|---|
| Change, module of 4 | 6 of 6 | 6 | 134 | 36 | 9.1 | 6.4 |
| Change, module of 12 | 6 of 6 | 6 | 380 | 36 | 18.9 | 8.3 |
| Repair, module of 4 | 4 of 4 | 3 | 129 | 80 | 10.2 | 11.0 |
| Repair, module of 12 | 4 of 4 | 3 | 374 | 80 | 21.7 | 14.7 |

- **The cost of a change no longer grows with the module** in written tokens: 36 for both sizes. The time still grows a little, because the module must be read.
- **Several mistakes at once got worse.** With three misspelled functions the model sent one function per answer and needed three answers; with the complete module it repaired all three at once. Small modules with repairs gain nothing in time.
- This is a part of the test tool (`NickLangPart` in `bench.py`). The language and its contract are unchanged.
