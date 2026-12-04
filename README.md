# Retail Customer Identity & Loyalty Pipeline

End-to-end analytics engineering pipeline that ingests fragmented In-Store POS, E-Commerce, and Loyalty data into Snowflake, resolves customer identities across channels, and exposes a Kimball star schema and semantic layer for self-serve BI.

## Architecture

```mermaid
flowchart LR
    A["generate_retail_data.py<br/>(CSV / JSON / JSONL)"] --> B["load_to_snowflake.py<br/>(Snowflake RAW.RETAIL)"]
    B --> C["dbt Staging<br/>(Clean & Deduplicate)"]
    C --> D["dbt Intermediate<br/>(Identity Waterfall & Tier History)"]
    D --> E["dbt Marts<br/>(dim_customers, fct_order_lines,<br/>fct_loyalty_events, mart_regional_performance)"]
    E --> F["MetricFlow Semantic Layer & BI"]
```

## Real-World Edge Cases Handled
* **Unlinked Guest Checkouts:** Shoppers who forget their loyalty card at POS (`pos_ln_001`) or check out as guests online (`web_ln_001`) are stitched via `loyalty_card_id` → normalized `email` → `phone` in `int_customer_identity`.
* **Duplicate POS Webhooks:** `pos_ln_002` arrives twice, 10 minutes apart, from a simulated terminal retry. `stg_pos__transactions` keeps the earliest `received_at` using `QUALIFY ROW_NUMBER()`.
* **Late-Arriving Batch Syncs:** `pos_late_01` occurs `2026-01-31` and arrives `2026-02-02`. `fct_order_lines` buckets revenue by `occurred_at` (January), not ingestion date.
* **Mid-Month Tier Changes:** `LOY-1006` upgrades from `Silver` to `Gold` on `2026-02-15`. `int_loyalty_tier_history` attributes January purchases to `Silver` and late-February purchases to `Gold`.
* **Returns & Point Clawbacks:** `web_ret_05` (`-£140.00` gross) and `loy_clw_05` (`-238` pts) reduce `net_revenue` and point balances without inflating `completed_orders`.

## Setup & Run
```bash
pip install pandas "snowflake-connector-python[pandas]" dbt-snowflake

# 1. Generate raw local files & load into Snowflake RAW
python scripts/generate_retail_data.py
python scripts/load_to_snowflake.py

# 2. Run dbt snapshots, models & data tests
cd transform
dbt deps
dbt snapshot
dbt build
```
