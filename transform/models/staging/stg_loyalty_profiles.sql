select
    loyalty_card_id,
    trim(full_name) as full_name,
    nullif(lower(trim(email)), '') as email,
    nullif(trim(phone), '') as phone,
    case
        when upper(trim(region)) in ('UK', 'UNITED KINGDOM') then 'UK'
        when upper(trim(region)) = 'EU' then 'EU'
        when upper(trim(region)) = 'US' then 'US'
        else 'Unknown'
    end as region,
    trim(signup_channel) as signup_channel,
    trim(initial_tier) as initial_tier,
    enrolled_at::timestamp_ntz as enrolled_at
from {{ source('retail_raw', 'loyalty_profiles') }}
