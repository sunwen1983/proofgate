"""ProofGate as an MCP server (stdio JSON-RPC): tools verify_contract, repair_contract."""
import json,sys
from proofgate import verify
from repair import suggest
TOOLS=[{"name":"verify_contract","description":"SMT-verify a requires/ensures contract; returns verified/counterexample/unknown","inputSchema":{"type":"object"}},
{"name":"repair_contract","description":"Find missing guards that make a contract verified","inputSchema":{"type":"object"}}]
def handle(req):
    m=req.get("method")
    if m=="tools/list": return {"tools":TOOLS}
    if m=="tools/call":
        name=req["params"]["name"]; args=req["params"].get("arguments",{})
        if name=="verify_contract":
            v=verify(args); return {"content":[{"type":"text","text":json.dumps({"status":v.status,"counterexample":v.counterexample,"receipt":v.receipt})}]}
        if name=="repair_contract":
            fixed,added=suggest(args); return {"content":[{"type":"text","text":json.dumps({"added":added,"contract":fixed})}]}
    if m=="initialize": return {"protocolVersion":"2024-11-05","capabilities":{},"serverInfo":{"name":"proofgate","version":"0.2.0"}}
    return {}
for line in sys.stdin:
    req=json.loads(line)
    if "id" in req:
        print(json.dumps({"jsonrpc":"2.0","id":req["id"],"result":handle(req)}),flush=True)
