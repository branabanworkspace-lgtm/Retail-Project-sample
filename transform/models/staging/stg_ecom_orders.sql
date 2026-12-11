select
    order_line_id,
    order_id,
    'Web' as channel,
    null::varchar as store_id,
    nullif(trim(loyalty_card_id), '') as loyalty_card_id,
    nullif(lower(trim(customer_email)), '') as customer_email,
    nullif(trim(customer_phone), '') as customer_phone,
    sku,
    category,
    quantity::integer as quantity,
    gross_amount::number(10, 2) as gross_amount,
    discount_amount::number(10, 2) as discount_amount,
    loyalty_voucher_amount::number(10, 2) as loyalty_voucher_amount,
    cogs_amount::number(10, 2) as cogs_amount,
    is_return::boolean as is_return,
    occurred_at::timestamp_ntz as occurred_at,
    ingested_at::timestamp_ntz as ingested_at
from {{ source('retail_raw', 'ecom_orders') }}
