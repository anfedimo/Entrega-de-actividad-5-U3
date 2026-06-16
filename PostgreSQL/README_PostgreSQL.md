# PostgreSQL / Supabase — Optimización de rendimiento Ecommify/Olist

## Objetivo

Esta carpeta contiene la implementación PostgreSQL de la Entrega 2 de la Unidad 5.

El objetivo es demostrar el uso de diseño relacional, tipos avanzados, extensiones, particionamiento e índices especializados para optimizar consultas críticas del caso Ecommify/Olist.

## Archivos

| Archivo | Descripción |
|---|---|
| `01_schema_and_optimization.sql` | Script principal con extensiones, tablas, datos de prueba, particionamiento, índices y consultas de validación |
| `02_queries_before_after.sql` | Consultas `EXPLAIN ANALYZE` para documentar evidencia antes/después |
| `README_PostgreSQL.md` | Documentación técnica de la implementación PostgreSQL |

## Extensiones utilizadas

| Extensión | Uso |
|---|---|
| `pg_trgm` | Búsqueda flexible por nombre de producto usando trigramas |
| `postgis` | Consultas geográficas sobre clientes y vendedores |

## Modelo implementado

### `products_pg`

Tabla principal de productos.

Incluye:

- `TEXT[]` para etiquetas del producto.
- `JSONB` para atributos flexibles.
- Categoría original y categoría traducida.
- Constraints para validar nombre y estructura JSON.

### `customers_pg`

Tabla de clientes con ubicación geográfica usando:

```sql
GEOGRAPHY(Point, 4326)
```

### `sellers_pg`

Tabla de vendedores con ubicación geográfica usando PostGIS.

### `sales_pg`

Tabla transaccional de ventas particionada por rango de fecha.

Se divide en particiones trimestrales:

- `sales_q1_2026`
- `sales_q2_2026`

## Tipos avanzados usados

| Tipo | Tabla | Uso |
|---|---|---|
| `JSONB` | `products_pg.attributes` | Atributos variables de productos |
| `JSONB` | `sales_pg.customer_info` | Información flexible de canal y pago |
| `TEXT[]` | `products_pg.tags` | Etiquetas del producto |
| `GEOGRAPHY(Point, 4326)` | `customers_pg.location` | Ubicación geográfica del cliente |
| `GEOGRAPHY(Point, 4326)` | `sellers_pg.location` | Ubicación geográfica del vendedor |

## Índices implementados

| Índice | Tipo | Objetivo |
|---|---|---|
| `idx_products_category_btree` | B-tree | Filtrar productos por categoría |
| `idx_products_attributes_gin` | GIN | Consultar atributos JSONB |
| `idx_products_name_trgm` | GIN + trigram | Optimizar búsquedas `ILIKE` |
| `idx_customers_location_gist` | GiST | Consultas geográficas sobre clientes |
| `idx_sellers_location_gist` | GiST | Consultas geográficas sobre vendedores |
| `idx_sales_sale_date_brin` | BRIN | Consultas por rango de fecha |
| `idx_sales_product_id_btree` | B-tree | Joins entre ventas y productos |
| `idx_sales_customer_info_gin` | GIN | Consultas sobre información JSONB de ventas |

## Particionamiento

La tabla `sales_pg` se particiona por rango de fecha usando:

```sql
PARTITION BY RANGE (sale_date)
```

Esto permite reducir el volumen de datos leído en consultas históricas o analíticas por período.

## Evidencias de optimización

Las evidencias principales están en la carpeta `evidencias/`.

| Evidencia | Descripción |
|---|---|
| `postgres_antes.png` | Consulta antes de la optimización usando `SEQ SCAN` |
| `postgres_despues.png` | Consulta después de crear índice trigram usando `BITMAP INDEX SCAN` |

La mejora evidenciada muestra el cambio de una lectura secuencial hacia un plan optimizado con índice.

## Consultas críticas

El archivo `02_queries_before_after.sql` incluye consultas para validar:

1. Búsqueda por nombre con `pg_trgm`.
2. Consulta sobre atributos `JSONB` con índice GIN.
3. Consulta geográfica con PostGIS y GiST.
4. Consulta por rango de fechas con particionamiento y BRIN.
5. Consulta analítica de ventas por categoría.

## Ejecución

Ejecutar primero:

```sql
\i PostgreSQL/01_schema_and_optimization.sql
```

Luego ejecutar las consultas de análisis:

```sql
\i PostgreSQL/02_queries_before_after.sql
```

En Supabase, los scripts pueden ejecutarse desde el SQL Editor.

## Recomendación para evidencias

Para capturar evidencia antes/después:

1. Ejecutar la consulta sin índice o antes de crear el índice.
2. Tomar captura del `EXPLAIN ANALYZE`.
3. Crear el índice correspondiente.
4. Ejecutar nuevamente la consulta.
5. Tomar captura del nuevo plan de ejecución.

## Resultado esperado

La implementación permite demostrar:

- uso de extensiones avanzadas;
- modelado relacional alineado a Ecommify/Olist;
- constraints y relaciones;
- particionamiento declarativo;
- índices especializados;
- análisis de rendimiento con `EXPLAIN ANALYZE`.
