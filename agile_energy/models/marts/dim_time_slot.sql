-- One row per half-hour of the UK clock, with the Octopus peak flagged.

select
    range as slot_index,
    make_time(range // 2, (range % 2) * 30, 0) as slot_start_local,
    range // 2 as hour_local,
    range between 32 and 37 as is_peak
from range(48)
