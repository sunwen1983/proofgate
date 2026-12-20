# ProofGate

**SMT-verified contracts for AI agent tool calls.** Rattle proves code correct at the language level. ProofGate verifies agent tool contracts at runtime: write `requires`/`ensures`, Z3 checks whether any input can violate them. UNSAT = verified for all inputs. SAT = concrete counterexample. Timeout = `unknown`, never dressed up as verified.

Model-agnostic by design: verification happens outside the model, so the same contract holds no matter which model or agent framework makes the call.

- Safe AST expression compiler (no eval), int/bool contracts, conditional transitions
- MCP gate: a tool call is allowed only with a verified contract receipt
- Runtime conformance: actual state transition checked against the declared one; mismatch quarantined

## Demo
```
verdict: verified
call 30: {'result': {'state': {'balance': 70}}, 'receipt': '1e57...'}
buggy verdict: Verdict(counterexample, ce={'balance': '0', 'amount': '1'})
buggy call: {'error': 'contract not verified: counterexample', ...}
```

## Honest limits
Verifies the contract + declared transition, not arbitrary code. int/bool only. Nonlinear/timeout cases return unknown. Conformance needs state exposed by the tool result.

Sibling of [mcpgate](https://github.com/sunwen1983/mcpgate): mcpgate routes and meters agent traffic; ProofGate verifies its correctness.

## Examples
- Conservation: transfer preserves a+b, verified for all amounts
- State machine: status transitions stay in range
- CLI: `python3 cli.py examples.json`
- Counterexample-guided repair: `repair.suggest(contract)` finds missing guards that make it verified
- HTTP service: `python3 server.py` then POST /verify or /repair with a contract JSON

## Install
```bash
pip install z3-solver
python3 cli.py examples.json
python3 demo.py
```

## Gate universe
[mcpgate](https://github.com/sunwen1983/mcpgate) routes agent traffic; ProofGate verifies its correctness. Integration: `mcpgate_integration.md`.
