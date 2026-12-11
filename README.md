# Retail Customer Identity & Loyalty Pipeline

End-to-end analytics engineering pipeline that ingests fragmented In-Store POS, E-Commerce, and Loyalty data into Snowflake, resolves customer identities across channels, and builds a dimensional star schema for BI reporting.

## Architecture

```mermaid
flowchart LR
    A["generate_retail_data.py<br/>(CSV / JSON / JSONL)"] --> B["load_to_snowflake.py<br/>(Snowflake RAW.RETAIL)"]
    B --> C["dbt Staging<br/>(Clean & Deduplicate)"]
    C --> D["dbt Intermediate<br/>(Identity Waterfall & Tier History)"]
    D --> E["dbt Marts<br/>(dim_customers, fct_order_lines, fct_loyalty_events)"]
    E --> F["BI Dashboard"]
```

## Real-World Edge Cases Handled
- **Unlinked Guest Checkouts:** Shoppers who forget their loyalty card at POS (`pos_ln_001`) or check out as guests online (`web_ln_001`) are stitched via `loyalty_card_id` -> normalized `email` -> `phone`.
- **Duplicate POS Webhooks:** `pos_ln_002` arrives twice, 10 minutes apart, from a simulated terminal retry. Staging keeps the earliest `received_at` using `QUALIFY ROW_NUMBER()`.
- **Late-Arriving Batch Syncs:** `pos_late_01` occurs `2026-01-31` and arrives `2026-02-02`. `fct_order_lines` buckets revenue by `occurred_at` (January), not ingestion date.
- **Mid-Month Tier Changes:** `LOY-1006` upgrades from `Silver` to `Gold` on `2026-02-15` (`loy_upg_06`). Tier history logic attributes January purchases to `Silver` and late-February purchases (`web_upg_06`) to `Gold`.
- **Returns & Point Clawbacks:** `web_ret_03` (`-£140.00` gross) and `loy_clw_03` (`-238` pts) reduce `net_revenue` and point balances without inflating `completed_orders`.

## Setup & Run
```bash
pip install pandas "snowflake-connector-python[pandas]" dbt-snowflake

# 1. Run scripts/setup_snowflake.sql in Snowflake to create RAW and ANALYTICS schemas

# 2. Generate raw local files & load into Snowflake RAW
python scripts/generate_retail_data.py
python scripts/load_to_snowflake.py

# 3. Run dbt models & data tests
cd transform
dbt build
```
## Dashboard Output
![Cozy Retail Dashboard](docs/dashboard_preview.png)
