"""Contract library: common dangerous tools, pre-verified."""
LIBRARY={
 "transfer_funds":{"vars":{"balance":"int","amount":"int"},"requires":["amount>0","amount<=balance","balance>=0"],"transition":{"balance":"balance-amount"},"ensures":["balance_>=0"]},
 "refund":{"vars":{"paid":"int","refunded":"int","amount":"int"},"requires":["amount>0","refunded+amount<=paid","paid>=0","refunded>=0"],"transition":{"refunded":"refunded+amount"},"ensures":["refunded_<=paid"]},
 "delete_account":{"vars":{"confirmed":"bool","deleted":"bool"},"requires":["confirmed"],"transition":{"deleted":"True"},"ensures":["deleted_"]},
 "rate_limit":{"vars":{"count":"int","limit":"int"},"requires":["count<limit","count>=0","limit>0"],"transition":{"count":"count+1"},"ensures":["count_<=limit"]},
}
