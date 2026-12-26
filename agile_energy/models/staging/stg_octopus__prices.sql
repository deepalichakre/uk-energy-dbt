
with source as (
    select *
    from {{ source('raw', 'octopus') }}
),
unnested as (
    select
        day,
        loaded_at_utc,
        unnest(results) as r
    from source
)

    select
        timezone('UTC', r.valid_from) as valid_from_utc,
        timezone('UTC', r.valid_to) as valid_to_utc,
        cast(r.value_exc_vat as double) as price_exc_vat_p_kwh,
        cast(r.value_inc_vat as double) as price_inc_vat_p_kwh,
        r.payment_method as payment_method,
        cast(day as date) as file_day,
        timezone('UTC', loaded_at_utc) as loaded_at_utc
    from unnested
