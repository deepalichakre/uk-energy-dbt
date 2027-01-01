-- One row per half-hour Agile price, with UK local date and slot keys and the weather at that time.
with prices as (
    select * from {{ ref('stg_octopus__prices') }}
),

weather as (
    select * from {{ ref('int_weather__half_hourly') }}
),

localised as (
    select
        *,
        timezone('Europe/London', timezone('UTC', valid_from_utc)) as valid_from_local
    from prices
)

select
    localised.valid_from_utc,
    localised.valid_to_utc,
    localised.valid_from_local,
    cast(localised.valid_from_local as date) as date_local,
    hour(localised.valid_from_local) * 2 + (minute(localised.valid_from_local) // 30) as slot_index,
    localised.price_inc_vat_p_kwh,
    localised.price_exc_vat_p_kwh,
    weather.temperature_c,
    weather.wind_speed_kmh,
    weather.cloud_cover_pct,
    weather.shortwave_radiation_w_m2,
    weather.source_api as weather_source_api
from localised
left join weather on localised.valid_from_utc = weather.slot_start_utc