-- ==============================================================================
-- Actividad 5 - Unidad 5
-- PostgreSQL / Supabase - Queries antes/después para evidencias de optimización
-- ==============================================================================

-- IMPORTANTE:
-- Para capturar evidencias antes/después, ejecutar los bloques "ANTES" antes de crear
-- los índices correspondientes o deshabilitando temporalmente ciertos planes si aplica.
-- El archivo 01_schema_and_optimization.sql deja los índices ya creados para la versión final.

-- ==============================================================================
-- 1. BÚSQUEDA DE PRODUCTOS POR NOMBRE - TRIGRAM
-- ==============================================================================

-- ANTES:
-- Sin índice trigram, PostgreSQL tiende a usar SEQ SCAN en búsquedas ILIKE.
EXPLAIN ANALYZE
SELECT *
FROM products_pg
WHERE name ILIKE '%laptop%';

-- ÍNDICE APLICADO:
-- CREATE INDEX idx_products_name_trgm
-- ON products_pg
-- USING GIN (name gin_trgm_ops);

-- DESPUÉS:
-- Con índice GIN + pg_trgm, la búsqueda puede usar Bitmap Index Scan.
EXPLAIN ANALYZE
SELECT *
FROM products_pg
WHERE name ILIKE '%laptop%';


-- ==============================================================================
-- 2. CONSULTA SOBRE JSONB - GIN
-- ==============================================================================

-- ANTES:
-- Sin índice GIN sobre JSONB, la consulta puede revisar muchos documentos.
EXPLAIN ANALYZE
SELECT *
FROM products_pg
WHERE attributes @> '{"brand": "TechCorp"}'::jsonb;

-- ÍNDICE APLICADO:
-- CREATE INDEX idx_products_attributes_gin
-- ON products_pg
-- USING GIN (attributes);

-- DESPUÉS:
-- Con índice GIN sobre JSONB, PostgreSQL puede optimizar búsquedas por atributos.
EXPLAIN ANALYZE
SELECT *
FROM products_pg
WHERE attributes @> '{"brand": "TechCorp"}'::jsonb;


-- ==============================================================================
-- 3. CONSULTA GEOGRÁFICA - POSTGIS + GIST
-- ==============================================================================

-- ANTES:
-- Sin índice GiST, una consulta geográfica puede evaluar muchos puntos.
EXPLAIN ANALYZE
SELECT
    customer_id,
    city,
    state
FROM customers_pg
WHERE ST_DWithin(
    location,
    ST_SetSRID(ST_MakePoint(-74.10, 4.65), 4326)::geography,
    5000
);

-- ÍNDICE APLICADO:
-- CREATE INDEX idx_customers_location_gist
-- ON customers_pg
-- USING GiST (location);

-- DESPUÉS:
-- Con índice GiST sobre geography, PostgreSQL puede acelerar búsquedas espaciales.
EXPLAIN ANALYZE
SELECT
    customer_id,
    city,
    state
FROM customers_pg
WHERE ST_DWithin(
    location,
    ST_SetSRID(ST_MakePoint(-74.10, 4.65), 4326)::geography,
    5000
);


-- ==============================================================================
-- 4. CONSULTA POR FECHA - PARTICIONAMIENTO + BRIN
-- ==============================================================================

-- ANTES:
-- Sin particionamiento o sin índice BRIN, consultas por rango de fecha pueden ser costosas
-- en tablas transaccionales grandes.
EXPLAIN ANALYZE
SELECT
    sale_date,
    COUNT(*) AS total_sales,
    SUM(amount) AS total_amount
FROM sales_pg
WHERE sale_date BETWEEN '2026-02-01' AND '2026-02-28'
GROUP BY sale_date
ORDER BY sale_date;

-- ÍNDICE APLICADO:
-- CREATE INDEX idx_sales_sale_date_brin
-- ON sales_pg
-- USING BRIN (sale_date);

-- DESPUÉS:
-- Con particionamiento por rango e índice BRIN, se reduce el volumen de datos revisado.
EXPLAIN ANALYZE
SELECT
    sale_date,
    COUNT(*) AS total_sales,
    SUM(amount) AS total_amount
FROM sales_pg
WHERE sale_date BETWEEN '2026-02-01' AND '2026-02-28'
GROUP BY sale_date
ORDER BY sale_date;


-- ==============================================================================
-- 5. CONSULTA ANALÍTICA DE VENTAS POR CATEGORÍA
-- ==============================================================================

EXPLAIN ANALYZE
SELECT
    p.category_english,
    COUNT(*) AS total_sales,
    SUM(s.amount) AS total_revenue,
    AVG(s.amount) AS avg_ticket
FROM sales_pg s
JOIN products_pg p ON p.product_id = s.product_id
WHERE s.sale_date BETWEEN '2026-01-01' AND '2026-03-31'
GROUP BY p.category_english
ORDER BY total_revenue DESC;