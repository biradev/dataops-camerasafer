--1  Total products

SELECT COUNT(*) AS total_products
FROM dbo.products;




--2  Products updated in last 30 days

SELECT COUNT(*) AS recently_updated_products
FROM dbo.products
WHERE date_modified >= DATEADD(day, -30, GETDATE());






--3  Average days since last update

SELECT 
  AVG(DATEDIFF(day, date_modified, GETDATE())) AS avg_days_since_update
FROM dbo.products;






--4  Products by category

SELECT categories, COUNT(*) AS product_count
FROM dbo.products
GROUP BY categories
ORDER BY product_count DESC;



