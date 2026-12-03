# Retail-Project-sample
# Stakeholder Discovery Brief: Omnichannel Customer & Loyalty Analytics

**Client / Engagement:** Cozy Retail (Omnichannel Apparel & Homeware)  
**Stakeholders Interviewed:** VP of Omnichannel Marketing, Head of Loyalty & CRM  
**Prepared By:** Analytics Engineering  
**Status:** Signed Off — Ready for Data Modeling & Semantic Layer Build  

---

## 1. Executive Context & Problem Statement
Cozy Retail operates physical stores (POS) alongside a direct-to-consumer e-commerce site and a points-based loyalty program (`Bronze`, `Silver`, `Gold`). Currently, in-store POS transactions, online orders, and loyalty point ledgers live in siloed source exports. Marketing can't link guest checkouts to loyalty profiles whilst Finance can't tell whether Gold-tier discounts are driving profitable repeat orders or simply eroding gross margin.

---

## 2. Core Business Decisions to Support
Every table, metric & dashboard view in this engagement must directly answer four commercial questions agreed during discovery:

1. **Identity Resolution Coverage:** *What percentage of anonymous in-store POS and guest e-commerce revenue can we deterministically stitch to a known customer profile using email and phone matching?*
2. **Loyalty Margin Economics:** *Do Gold-tier perks (15% member discount + 2x point accrual) erode net merchandising margin, or do they pay for themselves via higher 90-day repeat purchase frequency?*
3. **Omnichannel Value Multiplier:** *How much higher are Customer Lifetime Value (LTV) and Average Order Value (AOV) for stitched omnichannel shoppers (In-Store + Web) compared to single-channel shoppers?*
4. **Retention & Churn Prevention:** *Which high-value "Champion" loyalty members have had zero purchases in the last 60 days and should be prioritized for automated win-back campaigns?*

---

## 3. Agreed Grain & Dimensional Architecture Rules
To support self-serve BI and **Xavier** (natural-language analytics agent) without double-counting, all models adhere to strict grain separation:

* **Order Line Fact (`fct_order_lines`):** Grain = **1 row per order line item** across POS and E-commerce (`order_line_id`).
* **Loyalty Ledger Fact (`fct_loyalty_ledger`):** Grain = **1 row per point movement** (`loyalty_event_id`: `earn`, `redeem`, `expire`, `clawback`). Never joined directly to `fct_order_lines` in flat SQL; cross-fact analysis must aggregate via conformed dimensions (`dim_customer`, `dim_date`).
* **Unified Customer Dimension (`dim_customer`):** Grain = **1 row per resolved individual (`unified_customer_id`)**.
* **Loyalty Tier History (`dim_customer_tier_history` — SCD Type 2):** Tracks historical tier changes (`valid_from`, `valid_to`) so orders are attributed to the loyalty tier a customer held **at the exact timestamp of purchase**.

---

## 4. Business Rules & Edge Cases Resolved in Discovery

| Edge Case / Ambiguity | Agreed Business Rule | Verification ID in Synthetic Data |
| :--- | :--- | :--- |
| **Customer Identity Waterfall** | Match transactions to a `unified_customer_id` in strict priority order: (1) exact `loyalty_card_id`, (2) lowercase trimmed `email`, (3) E.164 normalized `phone`. If none match, assign `Anonymous` (`is_identified = false`). | `cust_02` (stitched via email), `cust_04` (stitched via phone), `pos_anon_*` (unmatched walk-in) |
| **Net Merchandising Revenue** | `gross_item_sales - item_discounts - loyalty_voucher_redeemed - returned_item_value`. Excludes sales tax/VAT and shipping fees. | `ecom_ret_01` & `pos_ret_01` (negative line items) |
| **Duplicate POS Webhooks** | POS terminals occasionally retry failed HTTP payloads with the same `order_line_id` and `occurred_at` but a later `received_at`. Deduplicate in staging keeping the earliest `received_at`. | `pos_dup_01` (received 10 mins after original) |
| **Late-Arriving Batch Data** | End-of-month store batch syncs can arrive after midnight on the 1st/2nd of the following month. Always report revenue by `occurred_at` (transaction time), never `ingested_at`. | `pos_late_01` (`occurred_at` Jan 31, `ingested_at` Feb 2) |
| **Mid-Month Tier Upgrades** | When a customer upgrades tier mid-month, prior orders remain attributed to their old tier; only orders occurring on or after `tier_effective_at` count toward the new tier. | `cust_06` upgrades `Silver` → `Gold` on `2026-02-15` |
| **Dirty Region & Null Values** | Standardize inconsistent region codes (`"UK"`, `"uk"`, `"United Kingdom"` → `"UK"`; `"EU"`, `"eu"` → `"EU"`; blank/null → `"Unknown"`). | `cust_01` through `cust_20` |
