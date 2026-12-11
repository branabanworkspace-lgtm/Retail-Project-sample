with order_summary as (
    select
        unified_customer_id,
        count(distinct case when not is_return then order_id end) as completed_orders,
        count(distinct case when not is_return then channel end) as channels_used,
        coalesce(sum(net_merchandising_revenue), 0)::number(10, 2) as lifetime_net_revenue,
        max(case when not is_return then occurred_at end) as last_order_at
    from {{ ref('int_unified_order_lines') }}
    where is_identified
    group by unified_customer_id
),

points_summary as (
    select
        loyalty_card_id,
        coalesce(sum(points_delta), 0)::integer as current_points_balance
    from {{ ref('stg_loyalty_events') }}
    group by loyalty_card_id
)

select
    p.loyalty_card_id as unified_customer_id,
    p.full_name,
    p.email,
    p.phone,
    p.region,
    p.signup_channel,
    p.initial_tier,
    p.enrolled_at,
    o.last_order_at,
    coalesce(th.tier, p.initial_tier) as current_tier,
    coalesce(o.completed_orders, 0) as completed_orders,
    coalesce(o.channels_used, 0) > 1 as is_omnichannel,
    coalesce(o.lifetime_net_revenue, 0)::number(10, 2) as lifetime_net_revenue,
    coalesce(pts.current_points_balance, 0) as current_points_balance
from {{ ref('stg_loyalty_profiles') }} as p
left join {{ ref('int_customer_tier_history') }} as th
    on
        p.loyalty_card_id = th.loyalty_card_id
        and th.effective_to is null
left join order_summary as o
    on p.loyalty_card_id = o.unified_customer_id
left join points_summary as pts
    on p.loyalty_card_id = pts.loyalty_card_id
