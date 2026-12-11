with all_orders as (
    select
        order_line_id,
        order_id,
        channel,
        store_id,
        loyalty_card_id,
        customer_email,
        customer_phone,
        sku,
        category,
        quantity,
        gross_amount,
        discount_amount,
        loyalty_voucher_amount,
        cogs_amount,
        is_return,
        occurred_at,
        ingested_at
    from {{ ref('stg_pos_transactions') }}

    union all

    select
        order_line_id,
        order_id,
        channel,
        store_id,
        loyalty_card_id,
        customer_email,
        customer_phone,
        sku,
        category,
        quantity,
        gross_amount,
        discount_amount,
        loyalty_voucher_amount,
        cogs_amount,
        is_return,
        occurred_at,
        ingested_at
    from {{ ref('stg_ecom_orders') }}
)

select
    o.order_line_id,
    o.order_id,
    o.channel,
    o.store_id,
    o.sku,
    o.category,
    o.quantity,
    o.gross_amount,
    o.discount_amount,
    o.loyalty_voucher_amount,
    o.cogs_amount,
    o.is_return,
    o.occurred_at,
    o.ingested_at,
    coalesce(
        by_card.loyalty_card_id,
        by_email.loyalty_card_id,
        by_phone.loyalty_card_id
    ) as loyalty_card_id,
    coalesce(
        by_card.loyalty_card_id,
        by_email.loyalty_card_id,
        by_phone.loyalty_card_id,
        'ANON-' || o.order_id
    ) as unified_customer_id,
    coalesce(
        by_card.loyalty_card_id,
        by_email.loyalty_card_id,
        by_phone.loyalty_card_id
    ) is not null as is_identified,
    case
        when by_card.loyalty_card_id is not null then 'loyalty_card'
        when by_email.loyalty_card_id is not null then 'email'
        when by_phone.loyalty_card_id is not null then 'phone'
        else 'anonymous'
    end as identity_match_method,
    coalesce(th.tier, 'Anonymous') as tier_at_purchase,
    (
        o.gross_amount - o.discount_amount - o.loyalty_voucher_amount
    )::number(10, 2) as net_merchandising_revenue
from all_orders as o
left join {{ ref('stg_loyalty_profiles') }} as by_card
    on o.loyalty_card_id = by_card.loyalty_card_id
left join {{ ref('stg_loyalty_profiles') }} as by_email
    on o.customer_email = by_email.email
left join {{ ref('stg_loyalty_profiles') }} as by_phone
    on o.customer_phone = by_phone.phone
left join {{ ref('int_customer_tier_history') }} as th
    on coalesce(
        by_card.loyalty_card_id,
        by_email.loyalty_card_id,
        by_phone.loyalty_card_id
    ) = th.loyalty_card_id
    and o.occurred_at >= th.effective_from
    and (o.occurred_at < th.effective_to or th.effective_to is null)
