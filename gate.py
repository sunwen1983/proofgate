"""MCP gate: tools/call allowed only if tool contract verified + runtime conformance."""
import json, sys
from proofgate import verify, conformance

class Gate:
    def __init__(self, contracts):  # tool name -> contract
        self.contracts=contracts; self.verdicts={t:verify(c) for t,c in contracts.items()}
    def call(self, tool, args, handler, state_before=None):
        v=self.verdicts.get(tool)
        if v is None: return {"error":f"no contract for {tool}"}
        if v.status!="verified":
            return {"error":f"contract not verified: {v.status}","counterexample":v.counterexample}
        result=handler(args)
        if state_before is not None and isinstance(result,dict) and "state" in result:
            ok,msg=conformance(self.contracts[tool], {**state_before,**args}, result["state"])
            if not ok: return {"error":f"conformance failed: {msg}","quarantined":True}
        return {"result":result,"receipt":v.receipt}

class IdempotentGate(Gate):
    """Receipt binds to idempotency key, single-use; recheck requires at execution."""
    def __init__(self, contracts):
        super().__init__(contracts); self.used=set()
    def call(self, tool, args, handler, state_before=None, idempotency_key=None):
        if idempotency_key is not None:
            if idempotency_key in self.used:
                return {"error":"replay blocked: idempotency key already consumed"}
        # execution-time recheck of requires against current state
        if state_before is not None:
            from proofgate import compile_expr
            import z3
            env={**state_before, **args}
            for e in self.contracts[tool].get("requires",[]):
                v=compile_expr(e, env)
                ok=z3.is_true(z3.simplify(v)) if z3.is_expr(v) else bool(v)
                if not ok: return {"error":f"execution-time recheck failed: {e}"}
        result=super().call(tool,args,handler,state_before)
        if idempotency_key is not None and "error" not in result:
            self.used.add(idempotency_key)
        return result
