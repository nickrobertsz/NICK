# NICK, Native Intelligence Compiler Kit

A small programming language designed for AI authors. Pure, checked 32-bit integers, pipelines, exact duration units, holes, repairs by reference. v0.0.2 adds all comparisons, `count`, minus signs and holes inside expressions. No model is used at compile or run time.

- [Architecture contract, Revision 3, v0.0.2](NICK-Architecture-Contract-v0.0.2.md), which amends [Revision 2, v0.0.1](NICK-Architecture-Contract-v0.0.1.md) (locked)
- [Interfaces between the modules](docs/INTERFACES.md)
- Conformance reports: [v0.0.2](docs/REPORT-v0.0.2.md), [v0.0.1](docs/REPORT-v0.0.1.md)
- [Authoring tests: can a 4B model write NICK?](bench/README.md)
- [Proposal for v0.0.2](docs/PROPOSAL-v0.0.2.md) (approved and done)
- [Contributing](CONTRIBUTING.md): add your own functions to [`community/`](community/) by pull request

Python 3 with only the standard library. Tested on Python 3.14; written for 3.12 or newer, older versions are untested.

```sh
python3 -m nick build examples/compute.nick -o compute.json
python3 -m nick run compute.json compute '[-4,0,2,3]'      # {"status": "ok", "value": 13}
python3 -m nick check examples/tick.nick --release         # blocked by the hole H001
python3 -m nick session                                    # JSON lines for agents
tests/run_all.sh                                           # all checks
```

A session request carries its session and base revision:
`{"session": "...", "base": 0, "command": "submit", "source": "fn f(x: i32) -> i32 = x |> summ"}`.
Commands: `submit` (source), `inspect generated_source`, `query unresolved`, `explain E001`, `apply R001 ...`, `defer H001`, `resolve H001 EXPR`, `edit` (edits: list of node and replace), `plan verification`, `build` (mode), `run` (function, input), `test` (function, input, expected), `evidence`, `assume`, `propose`, `accept P001`.

[MIT license](LICENSE)
