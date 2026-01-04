with cleaned as (
    select 
        product_id,
        sku,
        name,
        categories,
        COALESCE(NULLIF(trim(brand),''), 'Unknown') as brand,
        case
            when price::numeric < 0 then NULL
            else price::numeric
        end as price,
        case
            when stock_quantity::int < 0 then NULL
            else stock_quantity::int 
        end as stock_quantity,
        resolution,
        compatibility,
        Description,
        created_at,
        updated_at
    from {{ref('stg_products')}}
),

ranked as (
    select *,
           row_number() over (partition by product_id order by updated_at desc) as rn
    from cleaned
)

select *
from ranked
where rn = 1
