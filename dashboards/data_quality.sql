--1 Products with negative stock

SELECT COUNT(*) AS negative_stock_products
FROM dbo.products
WHERE stock < 0;




--2 Unpublished products

SELECT COUNT(*) AS unpublished_products
FROM dbo.products
WHERE published = 0;




--3 Products with invalid price

SELECT COUNT(*) AS invalid_price_products
FROM dbo.products
WHERE regular_price IS NULL OR regular_price <= 0;




--4 Products by country

SELECT meta_country, COUNT(*) AS total_products
FROM dbo.products
GROUP BY meta_country
ORDER BY total_products DESC;