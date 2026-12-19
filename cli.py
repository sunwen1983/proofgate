import json,sys
from proofgate import verify
if __name__=="__main__":
    contract=json.load(open(sys.argv[1])); v=verify(contract)
    print(v.status); 
    if v.counterexample: print("counterexample:",v.counterexample)
    print("receipt:",v.receipt)
