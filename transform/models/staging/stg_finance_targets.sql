select
    trim(quarter) as quarter,
    trim(region) as region,
    target_net_revenue::number(10, 2) as target_net_revenue,
    target_stitch_rate::number(5, 4) as target_stitch_rate
from {{ source('retail_raw', 'finance_targets') }}
