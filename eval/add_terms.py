import json
import urllib.request

BASE = "http://localhost:8065"
TERMS = [
    {
        "businessTerm": "GMV",
        "description": "GMV是多少？GMV的计算口径：GMV = 已完成(completed)和待处理(pending)订单的total_amount之和，不含已取消(cancelled)订单。SQL: SELECT SUM(total_amount) FROM orders WHERE status IN ('completed','pending')",
        "synonyms": "成交总额,交易总额",
        "isRecall": 1,
        "agentId": 1,
    },
    {
        "businessTerm": "客单价",
        "description": "客单价是多少？客单价的计算口径：客单价 = 订单总金额 / 订单数。用户客单价 SQL: SELECT SUM(total_amount)/COUNT(id) FROM orders GROUP BY user_id，不限定订单状态。",
        "synonyms": "平均订单金额,单均金额",
        "isRecall": 1,
        "agentId": 1,
    },
    {
        "businessTerm": "复购用户",
        "description": "复购用户有多少？复购用户的定义：下单次数>=2次的用户。SQL: SELECT COUNT(*) FROM (SELECT user_id FROM orders GROUP BY user_id HAVING COUNT(*)>=2) t",
        "synonyms": "回头客,多次购买用户",
        "isRecall": 1,
        "agentId": 1,
    },
    {
        "businessTerm": "动销商品",
        "description": "动销商品有哪些？动销商品的定义：出现在订单明细order_items中的商品，至少被购买过一次；未出现在order_items中的商品是未动销商品。",
        "synonyms": "已售商品,有销量商品",
        "isRecall": 1,
        "agentId": 1,
    },
]

for term in TERMS:
    req = urllib.request.Request(
        BASE + "/api/business-knowledge",
        data=json.dumps(term, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        print(term["businessTerm"], resp.status, resp.read().decode("utf-8", "replace")[:200])

req = urllib.request.Request(
    BASE + "/api/business-knowledge/refresh-vector-store?agentId=1",
    data=b"",
    method="POST",
)
with urllib.request.urlopen(req, timeout=120) as resp:
    print("refresh", resp.status, resp.read().decode("utf-8", "replace")[:200])
