# NICK | Native Intelligence Compiler Kit

**NickLabs · Architecture contract · Revision 3 · 30 December 2026**

**Status.** Approved by the owner on 30 December 2026 as `docs/PROPOSAL-v0.0.2.md`. This revision amends [Revision 2](NICK-Architecture-Contract-v0.0.1.md), which stays unchanged. What is not named here is as in Revision 2. Every program that v0.0.1 accepts is accepted with the same meaning.

## Grammar, changed rules

```ebnf
body       = expr ;
stage      = "filter" "(" id "=>" sum comparison sum ")" | "map" "(" id "=>" sum ")" | "sum" | "count" ;
comparison = ">" | "<" | ">=" | "<=" | "==" | "!=" ;
atom       = id | integer | "-" atom | "?" id | "(" expr ")" ;
```

- **Comparisons** exist only in filter, one per filter, on two i32 values. There is still no boolean value, no `if`, no "and".
- **`count`** gives the number of elements of a list as i32. It is a stage only directly after `|>` and an ordinary identifier everywhere else. The proposal wanted a reserved word; Revision 2 itself names a parameter `count`, so that would have broken its own examples.
- **Minus** binds closer than `*`. A minus directly before an integer is part of the literal, so `-2147483648` is a valid literal; `2147483648` anywhere else is `LITERAL_RANGE`. Minus of the value -2147483648 is `OVERFLOW` at the minus.
- **Holes** may stand wherever a value may stand. Its place gives the type: the whole body has the result type of the function, the source of a stage is `[i32]`, everything else is i32. Labels stay unique in a module.
- After `Duration<ms>` the text `>=` is read as `>` and `=`, as before.

## Behavior

- A run that reaches a hole stops with `UNRESOLVED_HOLE` and its label. A run that never reaches it, for example inside a stage over an empty list, gives its value. An overflow before it is reported as overflow.
- Release refuses every hole, wherever it stands.
- `query unresolved` names for each hole its own expected type and all names visible at its place, lambda variables included.
- `resolve` accepts an expression, also one with new holes in it. A hole alone resolves nothing and is refused.
- The artifact carries version `0.0.2`.

## Acceptance cases, in addition to A01 to A13

| ID | Case | Expected |
|---|---|---|
| B01 | each comparison over [-2, -1, 0, 1, 2] against 0 | the elements for which it is true |
| B02 | `xs \|> filter(x => x != 0) \|> count` on [4, 0, 5] and [] | 2 and 0 |
| B03 | the module with a parameter named `count`, and `count` as a stage in the same module | both work |
| B04 | `-x` for 5 and for -2147483648 | -5; `OVERFLOW` at the minus |
| B05 | the literals `-2147483648`, `2147483648`, `1 - 2147483648` | value; `LITERAL_RANGE` twice |
| B06 | `filter(x => x > ?H001)` on [] and on [1] | [] ; unresolved with H001 |
| B07 | release with a hole inside an expression | blocked, `UNRESOLVED_HOLE` |
| B08 | `query unresolved`, then `resolve H001 0 - 1` inside an expression | type i32, inputs xs and x; published, meaning kept |
| B09 | every v0.0.1 example | same results as before |
