"""The numbers in the notes on aamar-shahzad.github.io, on made-up data.

Run it: uv run --with tiktoken python example.py
"""
import json
import random

import tiktoken

encode = tiktoken.get_encoding("o200k_base").encode
tokens = lambda text: len(encode(text))
random.seed(7)

# 40,000 made-up orders
orders = [
    {
        "id": 100000 + n,
        "store": random.randint(1, 50),
        "date": f"2026-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
        "amount": round(random.uniform(5, 300), 2),
        "status": random.choices(["paid", "refunded"], [95, 5])[0],
    }
    for n in range(40_000)
]
raw = json.dumps(orders)

# 1. Heavy lifting: read the data, or write code that reads it
script = """import json
rows = json.load(open("orders.json"))
hit = [r["amount"] for r in rows
       if r["store"] == 12 and r["status"] == "refunded" and r["date"].startswith("2026-03")]
print(json.dumps({"refunds": len(hit), "total": round(sum(hit), 2)}))"""
hit = [r["amount"] for r in orders if r["store"] == 12 and r["status"] == "refunded" and r["date"].startswith("2026-03")]
result = json.dumps({"refunds": len(hit), "total": round(sum(hit), 2)})
print("1. raw data:", round(len(raw) / 1e6, 1), "MB,", tokens(raw), "tokens")
print("   script plus result:", tokens(script) + tokens(result), "tokens, result", result)


# 2. Tools: the user comes from the session, never from the model
class NotAllowed(Exception):
    pass


def refund_total(session, store, month):
    if store not in session["stores"]:
        raise NotAllowed(f"no access to store {store}")
    rows = [o for o in orders if o["store"] == store and o["date"].startswith(month) and o["status"] == "refunded"]
    return {"store": store, "month": month, "refunds": len(rows), "total": round(sum(o["amount"] for o in rows), 2)}


session = {"user": "u1", "stores": [12, 14]}
print("2. allowed:", refund_total(session, 12, "2026-03"))
try:
    refund_total(session, 15, "2026-03")
except NotAllowed as error:
    print("   refused:", error)

# 3. Context: every model call sends the whole conversation again
page = json.dumps(orders[:500])
pointer = "Saved 500 orders to orders.json. Columns: id, store, date, amount, status."
base, step, turns = 2_000, 300, 10  # instructions and tool list, new text per turn, calls
resend = lambda kept: sum(base + kept + step * t for t in range(turns))
print("3. one tool result:", tokens(page), "tokens, pointer:", tokens(pointer))
print("   input over 10 calls, result kept:", resend(tokens(page)), " pointer kept:", resend(tokens(pointer)))

# 4. Runtime loss: chance that every step works, if each try works 95% of the time
for steps in (1, 5, 10, 15, 20):
    print(f"4. {steps:2d} steps: one try {0.95**steps:.1%}, one retry {(1 - 0.05**2)**steps:.1%}")

# 5. A tool's reply: everything, a cut list, or a cut list with few fields
random.seed(7)
late = [
    {"id": 200000 + n, "store": 12, "status": "late", "created": f"2026-03-{random.randint(1, 28):02d}",
     "due": f"2026-04-{random.randint(1, 28):02d}", "carrier": random.choice(["North Post", "City Bikes", "Road Freight"]),
     "customer_id": random.randint(10000, 99999), "items": random.randint(1, 9), "amount": round(random.uniform(5, 300), 2),
     "currency": "EUR", "updated_by": "system", "notes": ""}
    for n in range(312)
]
late.sort(key=lambda r: r["due"])
cut = {"count": len(late), "rows": late[:20]}
few = {"count": len(late), "rows": [{k: r[k] for k in ("id", "due", "carrier")} for r in late[:20]]}
print("5. all rows:", tokens(json.dumps(late)), " first 20:", tokens(json.dumps(cut)), " 3 fields:", tokens(json.dumps(few)))
