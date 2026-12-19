"""Counterexample-guided contract repair: suggest missing requires from counterexample."""
from proofgate import verify
import copy

def suggest(contract):
    v=verify(contract)
    if v.status=="verified": return contract, []
    # heuristic repairs: for each ensures var bound, add guard amount<=balance style
    candidates=[]
    vars_=list(contract["vars"])
    for a in vars_:
        for b in vars_:
            if a!=b: candidates.append(f"{a}<={b}")
            candidates.append(f"{a}>=0")
    tried=[]
    for c in candidates:
        if c in contract.get("requires",[]): continue
        trial=copy.deepcopy(contract); trial["requires"]=trial.get("requires",[])+[c]
        if verify(trial).status=="verified":
            return trial,[c]
        tried.append(c)
    # two guards
    for i,c1 in enumerate(candidates):
        for c2 in candidates[i+1:]:
            trial=copy.deepcopy(contract); trial["requires"]=trial.get("requires",[])+[c1,c2]
            if verify(trial).status=="verified": return trial,[c1,c2]
    return contract, []
