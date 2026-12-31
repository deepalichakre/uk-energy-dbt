-- One row per calendar day, Oct 2024 to Dec 2027, with weekend and bank holiday flags.
with days as (
    {{ dbt_utils.date_spine(
        datepart="day",
        start_date="cast('2024-10-01' as date)",
        end_date="cast('2028-01-01' as date)"
    ) }}
),

holidays as (
    select * from {{ ref('uk_bank_holidays') }}
)

select
    cast(days.date_day as date) as date_day,
    year(days.date_day) as year,
    month(days.date_day) as month,
    strftime(days.date_day, '%B') as month_name,
    isodow(days.date_day) as day_of_week,
    strftime(days.date_day, '%A') as day_name,
    isodow(days.date_day) in (6, 7) as is_weekend,
    holidays.holiday_date is not null as is_bank_holiday,
    holidays.holiday_name as holiday_name
from days
left join holidays on cast(days.date_day as date) = holidays.holiday_date