with tier_changes as (
    select
        loyalty_card_id,
        initial_tier as tier,
        enrolled_at as effective_from
    from {{ ref('stg_loyalty_profiles') }}

    union all

    select
        loyalty_card_id,
        new_tier as tier,
        occurred_at as effective_from
    from {{ ref('stg_loyalty_events') }}
    where event_type in ('tier_upgraded', 'tier_downgraded')
)

select
    loyalty_card_id,
    tier,
    effective_from,
    lead(effective_from) over (
        partition by loyalty_card_id
        order by effective_from asc
    ) as effective_to
from tier_changes
