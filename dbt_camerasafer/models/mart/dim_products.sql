select
    *,
    (case 
        when price IS NULL OR stock_quantity IS NULL OR brand = 'unknown' THEN 0.8
        else 1.0
    end) as quality_score
from {{ref('core_products_clean')}}
