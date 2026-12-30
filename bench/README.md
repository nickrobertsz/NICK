# Authoring test 1: can a 4B model write NICK?

Fixed before the first run. The model is Dory (4B), once on a PS4 and once on a laptop; the two use different engines, so they are two samples, not a repetition.

- 30 tasks (`tasks.py`): 20 functions to write, 6 refused programs to correct, 4 tasks with a missing decision where the right answer is a hole.
- The model gets `PRIMER.md` (grammar, rules, 4 examples; no example is a task) and one task. Temperature 0, no thinking, at most 4 answers.
- After a refusal it gets the real diagnostics and repair ids of the agent session. After a wrong result it gets one failing input (counted as a test hint).
- Control: the same 20 functions in Python with a one-line instruction, same limits, same tests. The model knows Python from training and has never seen NICK, so this shows the distance, not which language is better.
- Counted: solved at the first answer, solved without a test hint, solved within 4 answers, use of `apply`, tokens in and out.
- Target: NICK is usable by this model when at least 80 % of the 20 functions are solved within 4 answers on each machine. Holes: a guess instead of a hole counts as a failure.
