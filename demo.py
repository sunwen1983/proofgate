from gate import Gate
contract={"vars":{"balance":"int","amount":"int"},"requires":["amount>0","amount<=balance","balance>=0"],
 "transition":{"balance":"balance-amount"},"ensures":["balance_>=0"]}
bank={"balance":100}
def transfer(args):
    bank["balance"]-=args["amount"]; return {"state":{"balance":bank["balance"]}}
g=Gate({"transfer_funds":contract})
print("verdict:",g.verdicts["transfer_funds"].status)
print("call 30:",g.call("transfer_funds",{"amount":30},transfer,{"balance":100}))
print("bank:",bank)
# buggy contract gate blocks
buggy=dict(contract,requires=["amount>0"])
g2=Gate({"transfer_funds":buggy})
print("buggy verdict:",g2.verdicts["transfer_funds"])
print("buggy call:",g2.call("transfer_funds",{"amount":9999},transfer,{"balance":100}))
