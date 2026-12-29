-- Every complete UTC day must have exactly 48 half-hour prices.
-- The latest day is skipped: Octopus publishes its last two slots in the next batch.
with per_day as (
    select cast(valid_from_utc as date) as price_day, count(*) as slots
    from {{ ref('stg_octopus__prices') }}
    group by 1
),

latest as (
    select max(price_day) as latest_day from per_day
)

select per_day.*
from per_day
cross join latest
where per_day.slots <> 48
 and per_day.price_day < latest.latest_day