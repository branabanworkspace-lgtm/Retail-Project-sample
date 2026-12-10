import csv
import json
from pathlib import Path

out = Path("data/raw")
out.mkdir(parents=True, exist_ok=True)

# 1. 10 loyalty profiles with messy regions and missing contact fields
regions = ["UK", "uk", "United Kingdom", "EU", "US", ""]
profiles = []
for i in range(1, 11):
    profiles.append({
        "loyalty_card_id": f"LOY-{1000 + i}",
        "full_name": f"Shopper_{i:02d}",
        "email": f"shopper{i:02d}@example.com" if i % 4 else "",
        "phone": f"+447700900{i:03d}" if i % 3 else "",
        "region": regions[i % len(regions)],
        "signup_channel": "Web Checkout" if i % 2 else "In-Store Signup",
        "initial_tier": "Gold" if i <= 3 else ("Silver" if i <= 7 else "Bronze"),
        "enrolled_at": "2026-01-01T09:00:00Z",
    })

# 2. In-store POS transactions + edge cases (anonymous, duplicate, late arrival)
pos = []
for i in range(1, 9):
    gross = 180.0 if i <= 3 else 75.0
    pos.append({
        "order_line_id": f"pos_ln_{i:03d}",
        "order_id": f"pos_ord_{i:03d}",
        "store_id": f"STR-0{(i % 2) + 1}",
        "loyalty_card_id": f"LOY-{1000 + i}" if i % 2 == 0 else None,
        "customer_email": f"  SHOPPER{i:02d}@EXAMPLE.COM " if (i % 2 and i % 4) else None,
        "customer_phone": f"+447700900{i:03d}" if (i % 2 and i % 4 == 0) else None,
        "sku": f"SKU-0{i}",
        "category": "Outerwear" if i <= 3 else "Essentials",
        "quantity": 1,
        "gross_amount": gross,
        "discount_amount": round(gross * 0.15, 2) if i <= 3 else 0.0,
        "loyalty_voucher_amount": 0.0,
        "cogs_amount": round(gross * 0.45, 2),
        "is_return": False,
        "occurred_at": "2026-01-12T14:30:00Z",
        "received_at": "2026-01-12T14:30:05Z",
    })

pos.extend([
    {"order_line_id": "pos_anon_01", "order_id": "pos_ord_anon_01", "store_id": "STR-01", "loyalty_card_id": None, "customer_email": None, "customer_phone": None, "sku": "SKU-09", "category": "Accessories", "quantity": 1, "gross_amount": 50.0, "discount_amount": 0.0, "loyalty_voucher_amount": 0.0, "cogs_amount": 20.0, "is_return": False, "occurred_at": "2026-01-18T11:15:00Z", "received_at": "2026-01-18T11:15:03Z"},
    {"order_line_id": "pos_ln_002", "order_id": "pos_ord_002", "store_id": "STR-01", "loyalty_card_id": "LOY-1002", "customer_email": None, "customer_phone": None, "sku": "SKU-02", "category": "Outerwear", "quantity": 1, "gross_amount": 180.0, "discount_amount": 27.0, "loyalty_voucher_amount": 0.0, "cogs_amount": 81.0, "is_return": False, "occurred_at": "2026-01-12T14:30:00Z", "received_at": "2026-01-12T14:40:00Z"},
    {"order_line_id": "pos_late_01", "order_id": "pos_ord_late_01", "store_id": "STR-02", "loyalty_card_id": "LOY-1001", "customer_email": None, "customer_phone": None, "sku": "SKU-10", "category": "Homeware", "quantity": 1, "gross_amount": 200.0, "discount_amount": 30.0, "loyalty_voucher_amount": 0.0, "cogs_amount": 90.0, "is_return": False, "occurred_at": "2026-01-31T23:15:00Z", "received_at": "2026-02-02T08:00:00Z"},
])

# 3. Online orders + post-upgrade order + return
ecom = []
for i in range(1, 6):
    gross = 140.0 if i <= 3 else 60.0
    ecom.append({
        "order_line_id": f"web_ln_{i:03d}",
        "order_id": f"web_ord_{i:03d}",
        "loyalty_card_id": None,
        "customer_email": f"shopper{i:02d}@example.com" if i % 4 else None,
        "customer_phone": f"+447700900{i:03d}" if i % 4 == 0 else None,
        "sku": f"SKU-W{i}",
        "category": "Knitwear" if i <= 3 else "Essentials",
        "quantity": 1,
        "gross_amount": gross,
        "discount_amount": round(gross * 0.15, 2) if i <= 3 else 0.0,
        "loyalty_voucher_amount": 10.0 if i == 1 else 0.0,
        "cogs_amount": round(gross * 0.42, 2),
        "is_return": False,
        "occurred_at": "2026-02-10T19:20:00Z",
        "ingested_at": "2026-02-10T19:20:10Z",
    })

ecom.extend([
    {"order_line_id": "web_upg_06", "order_id": "web_ord_upg_06", "loyalty_card_id": "LOY-1006", "customer_email": "shopper06@example.com", "customer_phone": "+447700900006", "sku": "SKU-01", "category": "Outerwear", "quantity": 1, "gross_amount": 220.0, "discount_amount": 33.0, "loyalty_voucher_amount": 0.0, "cogs_amount": 95.0, "is_return": False, "occurred_at": "2026-02-22T16:00:00Z", "ingested_at": "2026-02-22T16:00:05Z"},
    {"order_line_id": "web_ret_03", "order_id": "web_ord_ret_03", "loyalty_card_id": "LOY-1003", "customer_email": "shopper03@example.com", "customer_phone": "+447700900003", "sku": "SKU-W3", "category": "Knitwear", "quantity": -1, "gross_amount": -140.0, "discount_amount": -21.0, "loyalty_voucher_amount": 0.0, "cogs_amount": -58.8, "is_return": True, "occurred_at": "2026-02-25T10:05:00Z", "ingested_at": "2026-02-25T10:05:08Z"},
])

# 4. Loyalty events (points earned, redeemed, tier upgrade, clawback)
events = [
    {"loyalty_event_id": f"loy_earn_{i:03d}", "loyalty_card_id": f"LOY-{1000 + i}", "event_type": "points_earned", "points_delta": 300 if i <= 3 else 75, "points_cost_gbp": 3.0 if i <= 3 else 0.75, "new_tier": None, "occurred_at": "2026-01-12T14:35:00Z"}
    for i in range(1, 9)
]
events.extend([
    {"loyalty_event_id": "loy_red_01", "loyalty_card_id": "LOY-1001", "event_type": "points_redeemed", "points_delta": -1000, "points_cost_gbp": 0.0, "new_tier": None, "occurred_at": "2026-02-10T19:20:00Z"},
    {"loyalty_event_id": "loy_upg_06", "loyalty_card_id": "LOY-1006", "event_type": "tier_upgraded", "points_delta": 0, "points_cost_gbp": 0.0, "new_tier": "Gold", "occurred_at": "2026-02-15T09:00:00Z"},
    {"loyalty_event_id": "loy_clw_03", "loyalty_card_id": "LOY-1003", "event_type": "points_clawback", "points_delta": -238, "points_cost_gbp": -2.38, "new_tier": None, "occurred_at": "2026-02-25T10:10:00Z"},
])

# 5. Quarterly targets
targets = [
    {"quarter": "2026-Q1", "region": "UK", "target_net_revenue": 2500.0, "target_stitch_rate": 0.85},
    {"quarter": "2026-Q1", "region": "EU", "target_net_revenue": 1200.0, "target_stitch_rate": 0.80},
    {"quarter": "2026-Q1", "region": "US", "target_net_revenue": 800.0, "target_stitch_rate": 0.75},
]

for name, rows in [("loyalty_profiles.csv", profiles), ("finance_targets.csv", targets)]:
    with (out / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

(out / "pos_transactions.json").write_text(json.dumps(pos, indent=2))
(out / "ecom_orders.jsonl").write_text("\n".join(json.dumps(r) for r in ecom))
(out / "loyalty_events.jsonl").write_text("\n".join(json.dumps(r) for r in events))
print("Done: 5 files written to data/raw/")
