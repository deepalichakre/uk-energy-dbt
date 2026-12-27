-- Hourly London weather spread to half-hour slots, so it lines up with Agile prices.
with weather as (
    select * from {{ ref('stg_openmeteo__weather_hourly') }}
),

offsets as (
    select * from (values (0), (30)) as t(minutes_after_hour)
)

select
    weather.hour_start_utc + to_minutes(offsets.minutes_after_hour) as slot_start_utc,
    weather.hour_start_utc,
    weather.temperature_c,
    weather.wind_speed_kmh,
    weather.cloud_cover_pct,
    weather.shortwave_radiation_w_m2,
    weather.source_api
    -- TODO 1: the other three weather measurements, plus source_api
from weather
cross join offsets
-- TODO 2: join offsets so each weather row appears twice