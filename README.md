# Retail-Project-sample
# Discovery Workshop Brief: Omnichannel Retail Performance & Loyalty Model
**Stakeholders:** VP of Merchandising, Head of Omnichannel Operations  
**Author:** Analytics Engineering Lead  
**Target Consumers:** Power BI / Tableau Executive Dashboards & Xavier (AI Analytics Agent)

---

## 1. Core Business Decisions to Support
1. **True Category Profitability (Net of Returns & Promos):** Which product categories generate high Gross Sales but erode margin due to post-purchase return spikes or heavy discounting?
2. **Loyalty Tier Migration Impact (Point-in-Time):** Does upgrading customers from `Standard` to `VIP` genuinely increase 90-day repeat purchase velocity, or do high-spend customers simply self-select into `VIP`?
3. **Regional Target Attainment:** Which regions (`UK`, `EU`, `NA`) are trailing quarterly Net Revenue targets, and how much unattributed revenue is stuck in dirty/null CRM region codes?
4. **Browse-to-Buy Conversion Thresholds:** At what weekly web session / `add_to_cart` frequency do `Standard` shoppers convert into repeat buyers?

---

## 2. Governed Metric Definitions & Semantic Guardrails (For BI & Xavier)

| Metric Name | Business Formula | Grain & Attribution Rule | Agent / BI Guardrail |
| :--- | :--- | :--- | :--- |
| **Gross Sales** | `SUM(quantity * unit_price)` for valid `order_created` events | Order line grain (`order_date`) | Must deduplicate webhook retries on `event_id` before summing. |
| **Net Sales** | `Gross Sales - Discount Amount - Returned Amount` | **Order-Date Attribution:** Returns (`order_returned`) are netted back against the **original `order_date`**, not the `return_date`. | Prevents artificial revenue spikes in Jan followed by negative net sales in Feb. |
| **Return Rate (%)** | `Returned Units / Gross Units Sold` | Product Category x Order Month | Exclude `cancelled_pre_shipment` items from return denominator. |
| **VIP Revenue Share** | `Net Sales from VIP Customers / Total Net Sales` | **Point-in-Time (SCD Type 2):** Evaluated using the customer's `loyalty_tier` at `order_timestamp`. | Never join `dim_customers` on current state; historical orders must reflect historical tier. |
| **Conversion Rate** | `Distinct Purchasing Customers / Distinct Active Web Session Customers` | Customer x Month | **Anti-Fan-Out Rule:** Never join `fct_web_sessions` directly to `fct_orders`; aggregate both to Customer-Month grain first. |

---

## 3. Known Source System Quirks Identified in Discovery
* **POS / E-Commerce Webhooks (`pos_order_events.json`):** Payment gateway retries occasionally send duplicate `order_created` payloads with the same `event_id` up to 15 minutes apart.
* **Cross-Month Returns (`pos_order_events.json`):** Customers have a 30-day return window; late-January purchases frequently generate return events in early February.
* **CRM Master Data (`crm_customers.csv`):** Legacy store imports contain inconsistent region strings (`"uk"`, `"UK"`, `"United Kingdom"`, `"eu"`, and blank strings `""`).
* **Web Clickstream (`web_clickstream.jsonl`):** Mobile app offline batching causes ~8% of sessions to arrive 24–48 hours after `event_timestamp` (`ingested_at > event_timestamp`).
