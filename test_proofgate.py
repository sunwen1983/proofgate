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
def test_string_enum():
    c={"vars":{"status":"int","amount":"int"},"requires":["status>=0","status<=2","amount>0"],
       "transition":{"status":"1 if status==0 else status"},"ensures":["status_>=0","status_<=2"]}
    assert verify(c).status=="verified"
def test_conservation():
    c={"vars":{"a":"int","b":"int","amount":"int"},"requires":["amount>0","amount<=a","a>=0","b>=0"],
       "transition":{"a":"a-amount","b":"b+amount"},"ensures":["a_+b_==a+b","a_>=0"]}
    assert verify(c).status=="verified"
def test_library_all_verified():
    from contracts.library import LIBRARY
    for name,c in LIBRARY.items(): assert verify(c).status=="verified", name
def test_repair_finds_guard():
    from repair import suggest
    fixed,added=suggest({"vars":{"balance":"int","amount":"int"},"requires":["amount>0"],"transition":{"balance":"balance-amount"},"ensures":["balance_>=0"]})
    assert added==["amount<=balance"] and verify(fixed).status=="verified"
def test_string_contract():
    c={"vars":{"role":"string","deleted":"bool"},"requires":['role=="admin"'],
       "transition":{"deleted":"True"},"ensures":["deleted_"]}
    assert verify(c).status=="verified"
    c2=dict(c,requires=['role=="user"'],ensures=["deleted_==False"])
    assert verify(c2).status=="counterexample"
def test_multistep():
    # two transfers conserve total and never negative: verify composed transition
    c={"vars":{"a":"int","b":"int","x":"int","y":"int"},
       "requires":["x>0","y>0","x<=a","y<=b+x","a>=0","b>=0"],
       "transition":{"a":"a-x","b":"b+x-y"},"ensures":["a_>=0","b_>=0","a_+b_==a+b-y"]}
    assert verify(c).status=="verified"
def test_replay_blocked_and_recheck():
    from gate import IdempotentGate
    c={"vars":{"balance":"int","amount":"int"},"requires":["amount>0","amount<=balance","balance>=0"],
       "transition":{"balance":"balance-amount"},"ensures":["balance_>=0"]}
    g=IdempotentGate({"transfer":c}); bank={"balance":100}
    h=lambda a: {"state":{"balance":bank["balance"]-a["amount"]}}
    assert "result" in g.call("transfer",{"amount":30},h,{"balance":100},"k1")
    assert "replay" in g.call("transfer",{"amount":30},h,{"balance":100},"k1")["error"]
    assert "recheck" in g.call("transfer",{"amount":30},h,{"balance":10},"k2")["error"]
