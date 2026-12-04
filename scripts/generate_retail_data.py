import csv
import json
from pathlib import Path

OUT = Path("data/raw")
OUT.mkdir(parents=True, exist_ok=True)


def write_csv(filename: str, rows: list[dict]) -> None:
    with (OUT / filename).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def write_jsonl(filename: str, rows: list[dict]) -> None:
    (OUT / filename).write_text("\n".join(json.dumps(r) for r in rows) + "\n")


regions = ["UK", "uk", "United Kingdom", "EU", "eu", "US", ""]
channels = ["In-Store Signup", "Web Checkout", "Mobile App"]

profiles = [
    {
        "loyalty_card_id": f"LOY-{1000 + i}",
        "full_name": f"Shopper_{i:02d}",
        "email": f"shopper{i:02d}@example.com" if i % 4 else "",
        "phone": f"+447700900{i:03d}" if i % 3 else "",
        "region": regions[i % len(regions)],
        "signup_channel": channels[i % len(channels)],
        "initial_tier": "Gold" if i <= 5 else ("Silver" if i <= 12 else "Bronze"),
        "enrolled_at": "2026-01-01T09:00:00Z",
    }
    for i in range(1, 21)
]

pos_transactions = []
for i in range(1, 16):
    is_gold = i <= 5
    gross = 180.0 if is_gold else 75.0
    pos_transactions.append({
        "order_line_id": f"pos_ln_{i:03d}",
        "order_id": f"pos_ord_{i:03d}",
        "store_id": f"STR-0{(i % 3) + 1}",
        "loyalty_card_id": f"LOY-{1000 + i}" if i % 2 == 0 else None,
        "customer_email": f"  SHOPPER{i:02d}@EXAMPLE.COM " if (i % 2 and i % 4) else None,
        "customer_phone": f"+447700900{i:03d}" if (i % 2 and i % 4 == 0 and i % 3) else None,
        "sku": f"SKU-APP-{(i % 5) + 1:02d}",
        "category": "Outerwear" if is_gold else "Essentials",
        "quantity": 1,
        "gross_amount": gross,
        "discount_amount": round(gross * 0.15, 2) if is_gold else 0.0,
        "loyalty_voucher_amount": 0.0,
        "cogs_amount": round(gross * 0.45, 2),
        "is_return": False,
        "occurred_at": "2026-01-12T14:30:00Z",
        "received_at": "2026-01-12T14:30:05Z",
    })

pos_transactions.extend([
    # Anonymous walk-in
    {"order_line_id": "pos_anon_01", "order_id": "pos_ord_anon_01", "store_id": "STR-01", "loyalty_card_id": None, "customer_email": None, "customer_phone": None, "sku": "SKU-ACC-09", "category": "Accessories", "quantity": 1, "gross_amount": 50.0, "discount_amount": 0.0, "loyalty_voucher_amount": 0.0, "cogs_amount": 20.0, "is_return": False, "occurred_at": "2026-01-18T11:15:00Z", "received_at": "2026-01-18T11:15:03Z"},
    # Duplicate webhook retry (10 mins after pos_ln_002)
    {"order_line_id": "pos_ln_002", "order_id": "pos_ord_002", "store_id": "STR-03", "loyalty_card_id": "LOY-1002", "customer_email": None, "customer_phone": None, "sku": "SKU-APP-03", "category": "Outerwear", "quantity": 1, "gross_amount": 180.0, "discount_amount": 27.0, "loyalty_voucher_amount": 0.0, "cogs_amount": 81.0, "is_return": False, "occurred_at": "2026-01-12T14:30:00Z", "received_at": "2026-01-12T14:40:00Z"},
    # Late-arriving Jan 31 batch synced Feb 2
    {"order_line_id": "pos_late_01", "order_id": "pos_ord_late_01", "store_id": "STR-02", "loyalty_card_id": "LOY-1001", "customer_email": None, "customer_phone": None, "sku": "SKU-HOM-01", "category": "Homeware", "quantity": 1, "gross_amount": 200.0, "discount_amount": 30.0, "loyalty_voucher_amount": 0.0, "cogs_amount": 90.0, "is_return": False, "occurred_at": "2026-01-31T23:15:00Z", "received_at": "2026-02-02T08:00:00Z"},
])

ecom_orders = []
for i in range(1, 11):
    is_gold = i <= 5
    gross = 140.0 if is_gold else 60.0
    ecom_orders.append({
        "order_line_id": f"web_ln_{i:03d}",
        "order_id": f"web_ord_{i:03d}",
        "loyalty_card_id": None,  # Guest checkout to test email/phone stitching
        "customer_email": f"shopper{i:02d}@example.com" if i % 4 else None,
        "customer_phone": f"+447700900{i:03d}" if i % 4 == 0 else None,
        "sku": f"SKU-WEB-{(i % 4) + 1:02d}",
        "category": "Knitwear" if is_gold else "Essentials",
        "quantity": 1,
        "gross_amount": gross,
        "discount_amount": round(gross * 0.15, 2) if is_gold else 0.0,
        "loyalty_voucher_amount": 10.0 if i in (1, 2) else 0.0,
        "cogs_amount": round(gross * 0.42, 2),
        "is_return": False,
        "occurred_at": "2026-02-10T19:20:00Z",
        "ingested_at": "2026-02-10T19:20:10Z",
    })

ecom_orders.extend([
    # Post-upgrade order (Shopper_06 upgraded Silver -> Gold Feb 15)
    {"order_line_id": "web_upg_06", "order_id": "web_ord_upg_06", "loyalty_card_id": "LOY-1006", "customer_email": "shopper06@example.com", "customer_phone": "+447700900006", "sku": "SKU-APP-01", "category": "Outerwear", "quantity": 1, "gross_amount": 220.0, "discount_amount": 33.0, "loyalty_voucher_amount": 0.0, "cogs_amount": 95.0, "is_return": False, "occurred_at": "2026-02-22T16:00:00Z", "ingested_at": "2026-02-22T16:00:05Z"},
    # Returned item
    {"order_line_id": "web_ret_05", "order_id": "web_ord_ret_05", "loyalty_card_id": "LOY-1005", "customer_email": "shopper05@example.com", "customer_phone": "+447700900005", "sku": "SKU-WEB-02", "category": "Knitwear", "quantity": -1, "gross_amount": -140.0, "discount_amount": -21.0, "loyalty_voucher_amount": 0.0, "cogs_amount": -58.8, "is_return": True, "occurred_at": "2026-02-25T10:05:00Z", "ingested_at": "2026-02-25T10:05:08Z"},
])

loyalty_events = [
    {
        "loyalty_event_id": f"loy_earn_jan_{i:03d}",
        "loyalty_card_id": f"LOY-{1000 + i}",
        "event_type": "points_earned",
        "points_delta": 306 if i <= 5 else 75,
        "points_cost_gbp": 3.06 if i <= 5 else 0.75,
        "new_tier": None,
        "occurred_at": "2026-01-12T14:35:00Z",
    }
    for i in range(1, 16)
]

loyalty_events.extend([
    {"loyalty_event_id": "loy_red_01", "loyalty_card_id": "LOY-1001", "event_type": "points_redeemed", "points_delta": -1000, "points_cost_gbp": 0.0, "new_tier": None, "occurred_at": "2026-02-10T19:20:00Z"},
    {"loyalty_event_id": "loy_red_02", "loyalty_card_id": "LOY-1002", "event_type": "points_redeemed", "points_delta": -1000, "points_cost_gbp": 0.0, "new_tier": None, "occurred_at": "2026-02-10T19:20:00Z"},
    {"loyalty_event_id": "loy_tier_upg_06", "loyalty_card_id": "LOY-1006", "event_type": "tier_upgraded", "points_delta": 0, "points_cost_gbp": 0.0, "new_tier": "Gold", "occurred_at": "2026-02-15T09:00:00Z"},
    {"loyalty_event_id": "loy_tier_dng_03", "loyalty_card_id": "LOY-1003", "event_type": "tier_downgraded", "points_delta": 0, "points_cost_gbp": 0.0, "new_tier": "Silver", "occurred_at": "2026-03-10T09:00:00Z"},
    {"loyalty_event_id": "loy_clw_05", "loyalty_card_id": "LOY-1005", "event_type": "points_clawback", "points_delta": -238, "points_cost_gbp": -2.38, "new_tier": None, "occurred_at": "2026-02-25T10:10:00Z"},
])

targets = [
    {"quarter": "2026-Q1", "region": "UK", "target_net_revenue": 2500.0, "target_stitch_rate": 0.85},
    {"quarter": "2026-Q1", "region": "EU", "target_net_revenue": 1200.0, "target_stitch_rate": 0.80},
    {"quarter": "2026-Q1", "region": "US", "target_net_revenue": 800.0, "target_stitch_rate": 0.75},
]

if __name__ == "__main__":
    write_csv("loyalty_profiles.csv", profiles)
    write_csv("finance_targets.csv", targets)
    (OUT / "pos_transactions.json").write_text(json.dumps(pos_transactions, indent=2) + "\n")
    write_jsonl("ecom_orders.jsonl", ecom_orders)
    write_jsonl("loyalty_events.jsonl", loyalty_events)
    print("Generated 5 raw retail datasets in data/raw/")
