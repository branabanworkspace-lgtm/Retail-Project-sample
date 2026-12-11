select
    loyalty_event_id,
    trim(loyalty_card_id) as loyalty_card_id,
    trim(event_type) as event_type,
    points_delta::integer as points_delta,
    points_cost_gbp::number(10, 2) as points_cost_gbp,
    nullif(trim(new_tier), '') as new_tier,
    occurred_at::timestamp_ntz as occurred_at
from {{ source('retail_raw', 'loyalty_events') }}
