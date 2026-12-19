from proofgate import verify, conformance
BUGGY={"vars":{"balance":"int","amount":"int"},"requires":["amount>0"],
 "transition":{"balance":"balance-amount"},"ensures":["balance_>=0"]}
FIXED=dict(BUGGY, requires=["amount>0","amount<=balance"])
def test_buggy_counterexample():
    v=verify(BUGGY); assert v.status=="counterexample", v
    assert int(v.counterexample["amount"])>int(v.counterexample["balance"])
def test_fixed_verified(): assert verify(FIXED).status=="verified"
def test_conformance_ok(): assert conformance(FIXED,{"balance":100,"amount":30},{"balance":70})[0]
def test_conformance_catch(): assert not conformance(FIXED,{"balance":100,"amount":30},{"balance":0})[0]
def test_eval_injection_blocked():
    try:
        verify({"vars":{"x":"int"},"requires":["__import__('os').system('id')==0"],"ensures":["x>=0"]}); assert False
    except Exception: pass
def test_conditional_transition():
    c={"vars":{"balance":"int","amount":"int"},"requires":["amount>0","balance>=0"],
       "transition":{"balance":"balance-amount if amount<=balance else balance"},"ensures":["balance_>=0","balance_<=balance"]}
    assert verify(c).status=="verified"
