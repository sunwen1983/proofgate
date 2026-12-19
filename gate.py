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
