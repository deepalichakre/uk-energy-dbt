with peak_slots as (
    select count(distinct slot_index) as peak_slot_count
    from {{ ref('dim_time_slot') }}
    where is_peak = true
)

select peak_slot_count
from peak_slots
where peak_slot_count <> 6