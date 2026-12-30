# Proposal for v0.0.2 (approved by the owner on 30 December 2026, implemented)

The result is [contract revision 3](../NICK-Architecture-Contract-v0.0.2.md). One point differs: `count` did not become a reserved word, because the v0.0.1 contract itself uses it as a parameter name. The text below is the proposal as it was approved.

The v0.0.1 contract is locked; changing the language needs the owner's approval and a new contract revision. These proposals come from the authoring tests (`bench/README.md`), most useful first.

1. **All comparisons in filter: `<`, `<=`, `>=`, `==`, `!=`.** The most frequent slip in both tests. Today `a >= b` must be written `a > b - 1`, which even overflows when b is the smallest integer. Cost: small, one comparison instruction per operator.
2. **A `count` stage.** "How many" was often answered with `sum`. Cost: small. The word becomes reserved.
3. **Minus in front of a value: `-x`.** Cost: small. To decide: `-2147483648` as a literal, and overflow when that value is negated.
4. **Holes inside expressions: `filter(x => x > ?H001)`.** The model tried this by itself, and it says more than an empty body: only the limit is missing, the rest is decided. Cost: medium. To decide: types of partial holes, and what a run returns when it reaches one.

Test before and after: the same tasks as test 1 and 2 plus new ones, with the same limits.

Not proposed: a conditional expression, calls and division. They came up less often, and each needs a larger decision.
