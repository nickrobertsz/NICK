# Contributing to NICK

Pull requests are welcome, written by you, by your AI, or by both. Say in the pull request which model helped, if one did: how well models write NICK is what this project wants to find out.

## Add a function

1. Fork the repository and put two files into `community/`: `NAME.nick` with the function, and `NAME.json` with its tests. Copy `count_between` as a start.
2. Run `python3 tests/community.py`. Every function needs at least two cases, and no hole may be left.
3. Open a pull request with one function, or a few that belong together.

The test file:

```json
{
  "about": "One sentence: what the function does.",
  "cases": [
    {"function": "NAME", "input": [1, 2], "expected": {"status": "ok", "value": 3}},
    {"function": "NAME", "input": [2147483647, 1], "expected": {"status": "error", "code": "OVERFLOW"}}
  ]
}
```

Good cases are the empty list, negative numbers, the exact limits and an overflow.

[bench/PRIMER.md](bench/PRIMER.md) explains the language on one page; it also works as a prompt for a model.

## What the language cannot do yet

In v0.0.2 a function has exactly one parameter. There are no calls between functions, no `if`, no division and no state. The files in `community/` are therefore separate, tested programs and not yet a library that other code can import.

If your function needs something that is missing, that is useful too: open an [issue](https://github.com/nickrobertsz/NICK/issues) with the function you wanted to write and the piece that was missing. These cases help decide what comes next.

## Change the compiler

Fixes, better help texts (`nick/help.py`) and tests can go straight into a pull request. Run `tests/run_all.sh` first. New syntax or a new meaning needs an issue before the code, because the language is defined by its [contract](NICK-Architecture-Contract-v0.0.2.md). The contract files themselves are not changed by pull requests.

Python 3.12 or newer, standard library only. Contributions are under the [MIT license](LICENSE) of the project.
