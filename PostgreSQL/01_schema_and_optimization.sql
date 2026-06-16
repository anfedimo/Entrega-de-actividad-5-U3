-- ==============================================================================
-- Actividad 5 - Unidad 5
-- PostgreSQL / Supabase - Implementación y optimización para Ecommify/Olist
-- ==============================================================================

-- ==============================================================================
-- 1. EXTENSIONES
-- ==============================================================================

-- Búsqueda difusa / trigramas para nombres de productos
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Soporte geográfico para coordenadas de clientes/sellers/sedes
CREATE EXTENSION IF NOT EXISTS postgis;

-- ==============================================================================
-- 2. LIMPIEZA PARA EJECUCIÓN REPRODUCIBLE
-- ==============================================================================

DROP TABLE IF EXISTS sales_pg CASCADE;
DROP TABLE IF EXISTS sales_q1_2026 CASCADE;
DROP TABLE IF EXISTS sales_q2_2026 CASCADE;
DROP TABLE IF EXISTS customers_pg CASCADE;
DROP TABLE IF EXISTS sellers_pg CASCADE;
DROP TABLE IF EXISTS products_pg CASCADE;

-- ==============================================================================
-- 3. TABLAS BASE ALINEADAS A ECOMMIFY / OLIST
-- ==============================================================================

-- Tabla principal de productos
-- Usa tipos avanzados:
-- - TEXT[] para etiquetas
-- - JSONB para atributos flexibles
CREATE TABLE products_pg (
    product_id BIGSERIAL PRIMARY KEY,
    olist_product_id TEXT UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    category_original VARCHAR(120),
    category_english VARCHAR(120),
    tags TEXT[] DEFAULT '{}',
    attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_product_name_not_empty CHECK (length(trim(name)) > 0),
    CONSTRAINT chk_attributes_is_object CHECK (jsonb_typeof(attributes) = 'object')
);

-- Tabla de clientes con geolocalización
CREATE TABLE customers_pg (
    customer_id BIGSERIAL PRIMARY KEY,
    olist_customer_id TEXT UNIQUE NOT NULL,
    city VARCHAR(120),
    state CHAR(2),
    location GEOGRAPHY(Point, 4326),

    CONSTRAINT chk_customer_state_length CHECK (state IS NULL OR length(state) = 2)
);

-- Tabla de vendedores con geolocalización
CREATE TABLE sellers_pg (
    seller_id BIGSERIAL PRIMARY KEY,
    olist_seller_id TEXT UNIQUE NOT NULL,
    city VARCHAR(120),
    state CHAR(2),
    location GEOGRAPHY(Point, 4326),

    CONSTRAINT chk_seller_state_length CHECK (state IS NULL OR length(state) = 2)
);

-- ==============================================================================
-- 4. TABLA TRANSACCIONAL PARTICIONADA
-- ==============================================================================

-- Tabla de ventas / órdenes analíticas.
-- Se particiona por rango de fecha para mejorar consultas históricas.
CREATE TABLE sales_pg (
    sale_id BIGSERIAL,
    product_id BIGINT NOT NULL,
    customer_id BIGINT,
    seller_id BIGINT,
    order_id TEXT NOT NULL,
    customer_info JSONB NOT NULL DEFAULT '{}'::jsonb,
    amount NUMERIC(12,2) NOT NULL,
    sale_date DATE NOT NULL,

    CONSTRAINT chk_sale_amount_positive CHECK (amount >= 0),
    CONSTRAINT fk_sales_product FOREIGN KEY (product_id) REFERENCES products_pg(product_id),
    CONSTRAINT fk_sales_customer FOREIGN KEY (customer_id) REFERENCES customers_pg(customer_id),
    CONSTRAINT fk_sales_seller FOREIGN KEY (seller_id) REFERENCES sellers_pg(seller_id)
) PARTITION BY RANGE (sale_date);

CREATE TABLE sales_q1_2026
PARTITION OF sales_pg
FOR VALUES FROM ('2026-01-01') TO ('2026-04-01');

CREATE TABLE sales_q2_2026
PARTITION OF sales_pg
FOR VALUES FROM ('2026-04-01') TO ('2026-07-01');

-- ==============================================================================
-- 5. DATOS DE PRUEBA PARA EXPLAIN ANALYZE
-- ==============================================================================

INSERT INTO products_pg (
    olist_product_id,
    name,
    category_original,
    category_english,
    tags,
    attributes
)
SELECT
    'prod_' || gs,
    CASE
        WHEN gs % 5 = 0 THEN 'Laptop Pro ' || gs
        WHEN gs % 5 = 1 THEN 'Smartphone X ' || gs
        WHEN gs % 5 = 2 THEN 'Ergonomic Chair ' || gs
        WHEN gs % 5 = 3 THEN 'Running Shoes ' || gs
        ELSE 'Perfume Classic ' || gs
    END,
    CASE
        WHEN gs % 5 = 0 THEN 'informatica_acessorios'
        WHEN gs % 5 = 1 THEN 'telefonia'
        WHEN gs % 5 = 2 THEN 'moveis_escritorio'
        WHEN gs % 5 = 3 THEN 'esporte_lazer'
        ELSE 'perfumaria'
    END,
    CASE
        WHEN gs % 5 = 0 THEN 'computers_accessories'
        WHEN gs % 5 = 1 THEN 'telephony'
        WHEN gs % 5 = 2 THEN 'office_furniture'
        WHEN gs % 5 = 3 THEN 'sports_leisure'
        ELSE 'perfumery'
    END,
    ARRAY[
        CASE WHEN gs % 2 = 0 THEN 'featured' ELSE 'standard' END,
        CASE WHEN gs % 5 = 0 THEN 'electronics' ELSE 'catalog' END
    ],
    jsonb_build_object(
        'brand', CASE
            WHEN gs % 5 = 0 THEN 'TechCorp'
            WHEN gs % 5 = 1 THEN 'MobileInc'
            WHEN gs % 5 = 2 THEN 'OfficePlus'
            WHEN gs % 5 = 3 THEN 'RunFast'
            ELSE 'BeautyCo'
        END,
        'weight_g', 100 + gs,
        'photos_quantity', (gs % 6) + 1,
        'rating', round((3 + random() * 2)::numeric, 2)
    )
FROM generate_series(1, 50000) AS gs;

INSERT INTO customers_pg (
    olist_customer_id,
    city,
    state,
    location
)
SELECT
    'cust_' || gs,
    CASE WHEN gs % 2 = 0 THEN 'Bogota' ELSE 'Medellin' END,
    CASE WHEN gs % 2 = 0 THEN 'BO' ELSE 'AN' END,
    ST_SetSRID(
        ST_MakePoint(
            -74.10 + (random() / 10),
            4.60 + (random() / 10)
        ),
        4326
    )::geography
FROM generate_series(1, 5000) AS gs;

INSERT INTO sellers_pg (
    olist_seller_id,
    city,
    state,
    location
)
SELECT
    'seller_' || gs,
    CASE WHEN gs % 2 = 0 THEN 'Bogota' ELSE 'Cali' END,
    CASE WHEN gs % 2 = 0 THEN 'BO' ELSE 'VA' END,
    ST_SetSRID(
        ST_MakePoint(
            -74.05 + (random() / 10),
            4.65 + (random() / 10)
        ),
        4326
    )::geography
FROM generate_series(1, 500) AS gs;

INSERT INTO sales_pg (
    product_id,
    customer_id,
    seller_id,
    order_id,
    customer_info,
    amount,
    sale_date
)
SELECT
    ((gs - 1) % 50000) + 1,
    ((gs - 1) % 5000) + 1,
    ((gs - 1) % 500) + 1,
    'order_' || gs,
    jsonb_build_object(
        'channel', CASE WHEN gs % 3 = 0 THEN 'web' ELSE 'mobile' END,
        'payment_type', CASE WHEN gs % 2 = 0 THEN 'credit_card' ELSE 'pix' END
    ),
    round((20 + random() * 500)::numeric, 2),
    DATE '2026-01-01' + ((gs - 1) % 180)
FROM generate_series(1, 100000) AS gs;

-- ==============================================================================
-- 6. ÍNDICES ESPECIALIZADOS
-- ==============================================================================

-- B-tree para filtros frecuentes por categoría
CREATE INDEX idx_products_category_btree
ON products_pg (category_english);

-- GIN para búsquedas dentro de JSONB
CREATE INDEX idx_products_attributes_gin
ON products_pg
USING GIN (attributes);

-- GIN + trigram para búsqueda flexible por nombre
CREATE INDEX idx_products_name_trgm
ON products_pg
USING GIN (name gin_trgm_ops);

-- GiST para consultas geográficas sobre clientes
CREATE INDEX idx_customers_location_gist
ON customers_pg
USING GiST (location);

-- GiST para consultas geográficas sobre vendedores
CREATE INDEX idx_sellers_location_gist
ON sellers_pg
USING GiST (location);

-- BRIN para consultas por fecha en tabla grande particionada
CREATE INDEX idx_sales_sale_date_brin
ON sales_pg
USING BRIN (sale_date);

-- B-tree para relación ventas-productos
CREATE INDEX idx_sales_product_id_btree
ON sales_pg (product_id);

-- GIN sobre JSONB de información de cliente/transacción
CREATE INDEX idx_sales_customer_info_gin
ON sales_pg
USING GIN (customer_info);

-- ==============================================================================
-- 7. CONSULTAS DE VALIDACIÓN RÁPIDA
-- ==============================================================================

-- Búsqueda por nombre usando índice trigram
EXPLAIN ANALYZE
SELECT *
FROM products_pg
WHERE name ILIKE '%laptop%';

-- Búsqueda por atributos JSONB usando índice GIN
EXPLAIN ANALYZE
SELECT *
FROM products_pg
WHERE attributes @> '{"brand": "TechCorp"}'::jsonb;

-- Consulta geográfica usando índice GiST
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

-- Consulta por rango de fechas usando particionamiento + BRIN
EXPLAIN ANALYZE
SELECT
    sale_date,
    COUNT(*) AS total_sales,
    SUM(amount) AS total_amount
FROM sales_pg
WHERE sale_date BETWEEN '2026-02-01' AND '2026-02-28'
GROUP BY sale_date
ORDER BY sale_date;