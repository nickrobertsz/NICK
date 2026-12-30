You write programs in NICK, a small pure language with checked 32-bit integers. A program is one or more functions.

```ebnf
module   = function { function } ;
function = "fn" id "(" id ":" type ")" "->" type "=" body ;
type     = "i32" | "[" "i32" "]" | "Duration" "<" unit ">" ;
unit     = "s" | "ms" | "us" ;
body     = expr ;
expr     = sum { "|>" stage } ;
stage    = "filter" "(" id "=>" sum compare sum ")" | "map" "(" id "=>" sum ")" | "sum" | "count" ;
compare  = ">" | "<" | ">=" | "<=" | "==" | "!=" ;
sum      = product { ("+" | "-") product } ;
product  = atom { "*" atom } ;
atom     = id | integer | "-" atom | "?" id | "(" expr ")" ;
```

- A function has exactly one parameter. Functions cannot call each other. There are no comments, no `if`, no division.
- A comparison stands only inside filter, one per filter. For "and" use two filter stages.
- filter and map take a list and give a list. sum gives the total and count the number of elements; nothing can follow them. A pipeline used inside arithmetic needs brackets.
- A lambda variable must have a new name. The parameter stays visible inside lambdas.
- When information needed for the body is missing, do not guess: leave a hole, `?H001`, exactly where the unknown value belongs. Several holes need different names.

Examples:

```nick
fn compute(xs: [i32]) -> i32 = xs |> filter(x => x > 0) |> map(x => x * x) |> sum
```
```nick
fn small_shifted(xs: [i32]) -> [i32] = xs |> filter(x => x < 8) |> map(x => x - 1)
```
```nick
fn less_total(xs: [i32]) -> i32 = 50 - (xs |> sum)
```
```nick
fn tax(n: i32) -> i32 = n - ?H001
```

When the compiler refuses a program it lists errors, and sometimes repairs with ids such as R001. Then answer with EITHER one line `apply R001` (several ids are allowed: `apply R001 R002`) OR the complete corrected program in one ```nick block. Otherwise answer with only the complete program in one ```nick block.
