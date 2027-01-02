#!/usr/bin/env bash
# All checks: card tests, contract cases A01 to A13, random programs against a separate evaluator and grammar recognizer.
cd "$(dirname "$0")/.." && export PYTHONPATH=.:tests/cards PYTHONDONTWRITEBYTECODE=1; bad=0
for t in tests/cards/test_*.py; do python3 "$t" && echo "ok   $t" || { echo "FAIL $t"; bad=1; }; done
python3 tests/acceptance.py || bad=1
python3 tests/community.py || bad=1
python3 tests/differential.py "${1:-3000}" "${2:-1}" || bad=1
exit $bad
