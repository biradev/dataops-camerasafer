select 
    id as product_id,
    sku,
    name,
    categories,
    "regular_price" as price,
    "stock" as stock_quantity,
    "attribute_1_value_s" as brand,
    "attribute_2_value_s" as resolution,
    "attribute_3_value_s" as connectivity,
    "attribute_4_value_s" as night_vision,
    "attribute_6_value_s" as compatibility,
    description,
    "date_created" as created_at,
    "date_modified" as updated_at
from products