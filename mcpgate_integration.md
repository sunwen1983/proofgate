# ProofGate + mcpgate integration
mcpgate routes and meters MCP traffic. ProofGate verifies tool contracts.
Run ProofGate HTTP service, point mcpgate policy hook at POST /verify:
- tool registration: contract verified -> receipt stored
- tools/call: no verified receipt -> blocked at gateway
- counterexample -> returned to agent for repair via POST /repair
