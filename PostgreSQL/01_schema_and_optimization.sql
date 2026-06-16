-- ==============================================================================
-- 1. EXTENSIONES Y TIPOS AVANZADOS
-- ==============================================================================
-- Activamos pg_trgm para búsquedas de texto borrosas (fuzzy search) de alto rendimiento
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Tabla principal de productos usando tipos nativos avanzados (Arrays y JSONB)
CREATE TABLE products_pg (
                             product_id SERIAL PRIMARY KEY,
                             name VARCHAR(255) NOT NULL,
                             tags TEXT[],                  -- Tipo Array para etiquetas
                             attributes JSONB,             -- Tipo JSONB para atributos polimórficos
                             created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insertamos datos de prueba para que el EXPLAIN ANALYZE tenga algo que medir
INSERT INTO products_pg (name, tags, attributes) VALUES
                                                     ('Laptop Pro 15', ARRAY['electronics', 'computer'], '{"brand": "TechCorp", "ram": "16GB", "processor": "i7"}'::jsonb),
                                                     ('Smartphone X', ARRAY['electronics', 'mobile'], '{"brand": "MobileInc", "storage": "256GB"}'::jsonb),
                                                     ('Ergonomic Chair', ARRAY['furniture', 'office'], '{"color": "black", "material": "mesh"}'::jsonb);

-- ==============================================================================
-- 2. PARTICIONAMIENTO DECLARATIVO
-- ==============================================================================
-- Particionamos la tabla de ventas transaccionales por rangos de fecha
CREATE TABLE sales_pg (
                          sale_id SERIAL,
                          product_id INT NOT NULL,
                          customer_info JSONB NOT NULL,
                          amount DECIMAL(10,2) NOT NULL,
                          sale_date DATE NOT NULL
) PARTITION BY RANGE (sale_date);

-- Creación de las particiones físicas trimestrales para 2026
CREATE TABLE sales_q1_2026 PARTITION OF sales_pg FOR VALUES FROM ('2026-01-01') TO ('2026-04-01');
CREATE TABLE sales_q2_2026 PARTITION OF sales_pg FOR VALUES FROM ('2026-04-01') TO ('2026-07-01');

-- ==============================================================================
-- 3. ESTRATEGIA DE INDEXACIÓN ESPECIALIZADA
-- ==============================================================================
-- Índice GIN (Generalized Inverted Index) para búsquedas dentro del JSONB
CREATE INDEX idx_products_attributes_gin ON products_pg USING GIN (attributes);

-- Índice GIN con Trigramas para búsquedas ultra rápidas de nombres de productos (Full-text)
CREATE INDEX idx_products_name_trgm ON products_pg USING GIN (name gin_trgm_ops);

-- ==============================================================================
-- 4. EVIDENCIAS DE MEJORA DE RENDIMIENTO (Tomar pantallazo en Supabase)
-- ==============================================================================
-- Ejecuta esto en Supabase para obtener el plan de ejecución y el tiempo en milisegundos
EXPLAIN ANALYZE
SELECT * FROM products_pg WHERE name ILIKE '%laptop%';

EXPLAIN ANALYZE
SELECT * FROM products_pg WHERE attributes @> '{"brand": "TechCorp"}'::jsonb;