
-- One row per half-hour Agile price, London (region C), timestamps in UTC.

with source as (
    select *
    from {{ source('raw', 'weather') }}
),
unnested as (
    select
        cast(unnest(response.hourly.time) as timestamp) as hour_start_utc,
        cast(unnest(response.hourly.temperature_2m) as double) as temperature_c,
        cast(unnest(response.hourly.wind_speed_10m) as double) as wind_speed_kmh,
        cast(unnest(response.hourly.cloud_cover) as double) as cloud_cover_pct,
        cast(unnest(response.hourly.shortwave_radiation) as double) as shortwave_radiation_w_m2,
        source_api as source_api,
        cast(response.latitude as double) as grid_latitude,
        cast(response.longitude as double) as grid_longitude,
        cast(day as date) as file_day,
        timezone('UTC', loaded_at_utc) as loaded_at_utc
    from source
)
select *
from unnested
