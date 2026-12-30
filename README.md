# NICK, Native Intelligence Compiler Kit

A small programming language designed for AI authors. v0.0.1 is the first compiler: pure, checked 32-bit integers, pipelines, exact duration units, holes, repairs by reference. No model is used at compile or run time.

- [Architecture contract, Revision 2](NICK-Architecture-Contract-v0.0.1.md) (locked)
- [Interfaces between the modules](docs/INTERFACES.md)
- [Conformance report](docs/REPORT-v0.0.1.md)

Needs Python 3.12 or newer, nothing else.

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
