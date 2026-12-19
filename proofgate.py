"""ProofGate v2: SMT-backed contract verification. Safe AST expression compiler, no eval."""
import ast, z3, json, hashlib

OPS={ast.Add:lambda a,b:a+b, ast.Sub:lambda a,b:a-b, ast.Mult:lambda a,b:a*b,
 ast.Gt:lambda a,b:a>b, ast.GtE:lambda a,b:a>=b, ast.Lt:lambda a,b:a<b, ast.LtE:lambda a,b:a<=b,
 ast.Eq:lambda a,b:a==b, ast.NotEq:lambda a,b:a!=b}

def compile_expr(src, env):
    tree=ast.parse(src, mode="eval").body
    def ev(n):
        if isinstance(n, ast.Constant):
            if isinstance(n.value,(int,bool,str)): return n.value
            raise ValueError(f"constant not allowed: {n.value!r}")
        if isinstance(n, ast.Name):
            if n.id not in env: raise ValueError(f"unknown var {n.id}")
            return env[n.id]
        if isinstance(n, ast.BinOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.left),ev(n.right))
        if isinstance(n, ast.Compare) and len(n.ops)==1 and type(n.ops[0]) in OPS:
            return OPS[type(n.ops[0])](ev(n.left),ev(n.comparators[0]))
        if isinstance(n, ast.BoolOp):
            vals=[ev(v) for v in n.values]
            return z3.And(vals) if isinstance(n.op,ast.And) else z3.Or(vals)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op,ast.Not): return z3.Not(ev(n.operand))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op,ast.USub): return -ev(n.operand)
        if isinstance(n, ast.IfExp): return z3.If(ev(n.test),ev(n.body),ev(n.orelse))
        raise ValueError(f"syntax not allowed: {ast.dump(n)}")
    return ev(tree)

class Verdict:
    def __init__(self,status,ce=None,receipt=None): self.status=status;self.counterexample=ce;self.receipt=receipt
    def __repr__(self): return f"Verdict({self.status}, ce={self.counterexample})"

def verify(contract):
    env={}
    for name,typ in contract["vars"].items():
        mk = z3.Int if typ=="int" else z3.Bool if typ=="bool" else z3.Real if typ=="float" else z3.String if typ=="string" else None
        if mk is None: raise ValueError(f"unsupported type {typ} (int/bool/float/string)")
        env[name]=mk(name); env[name+"_"]=mk(name+"_")
    s=z3.Solver(); s.set("timeout",contract.get("timeout_ms",5000))
    for e in contract.get("requires",[]): s.add(compile_expr(e,env))
    for var,expr in contract.get("transition",{}).items():
        s.add(env[var+"_"]==compile_expr(expr,env))
    ensures=[compile_expr(e,env) for e in contract.get("ensures",[])]
    if ensures: s.add(z3.Not(z3.And(ensures)))
    r=s.check(); receipt=hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest()
    if r==z3.unsat: return Verdict("verified",receipt=receipt)
    if r==z3.sat:
        m=s.model(); return Verdict("counterexample",{n:str(m[env[n]]) for n in contract["vars"] if m[env[n]] is not None},receipt)
    return Verdict("unknown",receipt=receipt)

def conformance(contract,before,after):
    # runtime: evaluate with concrete values via same safe compiler (z3 simplify)
    env=dict(before); env.update({k+"_":v for k,v in after.items()})
    for var,expr in contract.get("transition",{}).items():
        v=compile_expr(expr,env); v=z3.simplify(v) if z3.is_expr(v) else v
        if v!=after[var]: return False,f"transition mismatch {var}"
    for e in contract.get("ensures",[]):
        v=compile_expr(e,env); v=z3.is_true(z3.simplify(v)) if z3.is_expr(v) else bool(v)
        if not v: return False,f"ensures violated: {e}"
    return True,"ok"
