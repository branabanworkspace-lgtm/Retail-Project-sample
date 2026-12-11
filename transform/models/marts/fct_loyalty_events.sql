select
    loyalty_event_id,
    loyalty_card_id as unified_customer_id,
    event_type,
    points_delta,
    points_cost_gbp,
    new_tier,
    occurred_at,
    occurred_at::date as event_date,
    case when points_delta > 0 then points_delta else 0 end as points_earned,
    case when event_type = 'points_redeemed' then abs(points_delta) else 0 end as points_redeemed
from {{ ref('stg_loyalty_events') }}
