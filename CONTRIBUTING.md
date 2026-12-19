# Contributing
Run tests: `pip install z3-solver pytest && pytest -q`
Contracts: int/bool/float vars, requires/transition/ensures expressions (safe AST, no eval).
Honesty rule: never claim formal proof beyond what Z3 checked; unknown stays unknown.
