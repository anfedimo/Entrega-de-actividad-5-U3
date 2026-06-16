# Documento Técnico — Entrega 2 Unidad 5

## Optimización de rendimiento en PostgreSQL y MongoDB para Ecommify/Olist

### Integrantes

- ANDRES FERNANDO DIAZ MORENO
- CARLOS ALBERTO AREVALO MARTINEZ
- LUIS ALFREDO GONZALEZ MERCADO
- ANDRES CAMILO LOPEZ CASTRO

---

## 1. Resumen ejecutivo

Esta entrega presenta la implementación y optimización de rendimiento para el caso Ecommify/Olist usando dos motores de base de datos: PostgreSQL/Supabase y MongoDB Atlas.

En PostgreSQL se implementó un modelo relacional con tipos avanzados, extensiones, particionamiento e índices especializados. Se utilizaron `JSONB`, arrays, PostGIS, `pg_trgm`, índices B-tree, GIN, GiST y BRIN, junto con consultas `EXPLAIN ANALYZE` para validar mejoras de rendimiento.

En MongoDB se implementó un modelo documental para el catálogo de productos, con la colección `products` como entidad principal y la colección `reviews` como referencia externa. Se aplicaron índices compuestos siguiendo la regla ESR, índices parciales, índice de texto, aggregation pipeline optimizado, JSON Schema validation, estrategia teórica de sharding, replica set, Read/Write Concern y monitoreo.

La entrega incluye scripts, notebook ejecutado, documentación técnica, evidencias visuales y guion de video.

---

## 2. Contexto del caso Ecommify/Olist

Ecommify requiere soportar consultas de catálogo, búsquedas por producto, análisis de ventas, métricas de reseñas y consultas operativas sobre información transaccional.

El dataset Olist permite simular un entorno de comercio electrónico con productos, órdenes, vendedores, clientes, pagos y reseñas. A partir de esta información se diseñaron dos enfoques complementarios:

- PostgreSQL para modelado relacional, integridad, consultas transaccionales y análisis estructurado.
- MongoDB para catálogo flexible, documentos con atributos variables, métricas precalculadas y optimización documental.

---

## 3. Implementación PostgreSQL

### 3.1 Modelo implementado

La implementación PostgreSQL se encuentra en:

```text
PostgreSQL/01_schema_and_optimization.sql
```

Tablas principales:

| Tabla | Propósito |
|---|---|
| `products_pg` | Catálogo relacional de productos |
| `customers_pg` | Clientes con ubicación geográfica |
| `sellers_pg` | Vendedores con ubicación geográfica |
| `sales_pg` | Ventas transaccionales particionadas por fecha |
| `sales_q1_2026` | Partición de ventas Q1 2026 |
| `sales_q2_2026` | Partición de ventas Q2 2026 |

### 3.2 Tipos avanzados

| Tipo | Uso |
|---|---|
| `JSONB` | Atributos flexibles de productos e información transaccional |
| `TEXT[]` | Etiquetas de productos |
| `GEOGRAPHY(Point, 4326)` | Ubicación geográfica de clientes y vendedores |

### 3.3 Extensiones

| Extensión | Uso |
|---|---|
| `pg_trgm` | Búsqueda flexible por nombre de producto |
| `postgis` | Consultas geográficas |

### 3.4 Índices implementados

| Índice | Tipo | Objetivo |
|---|---|---|
| `idx_products_category_btree` | B-tree | Filtrar por categoría |
| `idx_products_attributes_gin` | GIN | Consultar atributos JSONB |
| `idx_products_name_trgm` | GIN + trigram | Optimizar búsquedas `ILIKE` |
| `idx_customers_location_gist` | GiST | Consultas geográficas sobre clientes |
| `idx_sellers_location_gist` | GiST | Consultas geográficas sobre vendedores |
| `idx_sales_sale_date_brin` | BRIN | Consultas por rango de fecha |
| `idx_sales_product_id_btree` | B-tree | Joins entre ventas y productos |
| `idx_sales_customer_info_gin` | GIN | Consultas sobre JSONB de ventas |

### 3.5 Particionamiento

La tabla `sales_pg` fue definida con particionamiento declarativo por rango de fecha:

```sql
PARTITION BY RANGE (sale_date)
```

Esto permite reducir el volumen de datos evaluado en consultas históricas o analíticas por período.

### 3.6 Evidencias PostgreSQL

Las evidencias visuales se encuentran en:

```text
evidencias/postgres_antes.png
evidencias/postgres_despues.png
```

La evidencia antes muestra una búsqueda con lectura secuencial (`SEQ SCAN`).  
La evidencia después muestra uso de índice (`BITMAP INDEX SCAN`) mediante `idx_products_name_trgm`.

Esto demuestra el impacto de `pg_trgm` + GIN para búsquedas flexibles por nombre de producto.

---

## 4. Implementación MongoDB

### 4.1 Archivos principales

| Archivo | Descripción |
|---|---|
| `MongoDB/Actividad_5_MongoDB_Optimizacion_Ecommify_COMPLETO.ipynb` | Notebook principal ejecutado |
| `MongoDB/01_indexes_and_aggregation.py` | Script de índices, explain y pipeline |
| `MongoDB/02_json_schema_validation.py` | Validación JSON Schema |
| `MongoDB/README_MongoDB.md` | Documentación de implementación |

### 4.2 Colecciones

#### `products`

Colección principal del catálogo.

Campos relevantes:

- `_id`
- `name`
- `category.original`
- `category.english`
- `price`
- `specifications`
- `computed_metrics`

#### `reviews`

Colección externa de reseñas.

Relación:

```text
products._id -> reviews.product_id
```

Campo de calificación:

```text
reviews.score
```

### 4.3 Patrones de diseño aplicados

| Patrón | Aplicación |
|---|---|
| Attribute Pattern | `specifications` agrupa atributos variables de productos |
| Computed Pattern | `computed_metrics` almacena métricas precalculadas |
| Extended Reference Pattern | `reviews.product_id` referencia a `products._id` |
| Bucket Pattern | Propuesta para agrupar métricas históricas por período |

### 4.4 Índices MongoDB

#### Índice compuesto ESR

```python
[
    ("category.english", 1),
    ("computed_metrics.total_units_sold", -1),
    ("price", 1)
]
```

Regla ESR:

| Componente | Campo |
|---|---|
| Equality | `category.english` |
| Sort | `computed_metrics.total_units_sold` |
| Range | `price` |

#### Índice parcial

```python
[
    ("computed_metrics.average_rating", -1),
    ("computed_metrics.total_units_sold", -1)
]
```

Filtro parcial:

```python
{
    "computed_metrics.total_units_sold": {"$gt": 0}
}
```

#### Índice de texto

```python
[
    ("name", "text"),
    ("category.english", "text")
]
```

Búsqueda validada con término real:

```text
perfumery
```

### 4.5 Aggregation pipeline optimizado

El pipeline incluye:

- `$match`
- `$project`
- `$lookup`
- `$unwind`
- `$addFields`
- `$group`
- `$sort`
- `$limit`

La optimización consiste en aplicar primero `$match` y `$project` para reducir el volumen de documentos antes de ejecutar el `$lookup` contra `reviews`.

Además se usa:

```python
allowDiskUse=True
```

para soportar escenarios analíticos de mayor volumen.

### 4.6 Validación de rendimiento

La validación se realiza con:

```python
db.command("explain", ..., verbosity="executionStats")
```

Métricas utilizadas:

- `executionTimeMillis`
- `totalDocsExamined`
- `totalKeysExamined`
- `nReturned`
- tiempo promedio del pipeline
- mejora porcentual

### 4.7 JSON Schema validation

Se implementó validación para:

- `products`
- `reviews`

Archivo:

```text
MongoDB/02_json_schema_validation.py
```

La configuración usa:

```python
validationLevel="moderate"
validationAction="warn"
```

Esto permite documentar reglas de calidad sin bloquear datos históricos ya cargados.

---

## 5. Sharding, replica set y consistencia

### 5.1 Sharding teórico

Shard key propuesta:

```javascript
{ "category.english": 1, "_id": "hashed" }
```

Justificación:

- `category.english` está alineado con consultas frecuentes del catálogo.
- `_id` con hash ayuda a distribuir documentos de forma más uniforme.
- Se reduce el riesgo de hotspots si una categoría concentra muchos productos.

El notebook incluye una simulación de distribución en tres shards.

### 5.2 Replica set

Se propone un replica set de tres nodos:

| Nodo | Rol | Zona |
|---|---|---|
| Nodo 1 | Primary | AZ-1 |
| Nodo 2 | Secondary | AZ-2 |
| Nodo 3 | Secondary | AZ-3 |

Esto permite disponibilidad, failover automático y separación de lecturas no críticas.

### 5.3 Read/Write Concern

| Operación | Read Preference | Read Concern | Write Concern |
|---|---|---|---|
| Actualización de producto | primary | majority | majority |
| Lectura de catálogo | secondaryPreferred | local | No aplica |
| Consulta antes de compra | primary | majority | No aplica |
| Creación de review | No aplica | No aplica | w:1 |
| Métricas analíticas | secondary | local | No aplica |

---

## 6. Monitoreo

La solución considera las siguientes herramientas de MongoDB Atlas:

- Performance Advisor
- Slow Query Log
- Query Profiler
- Index Usage Stats
- Metrics Dashboard

En el notebook se consulta `$indexStats` para revisar los índices disponibles y sus contadores de uso.

En PostgreSQL, la validación se realiza mediante `EXPLAIN ANALYZE`, observando:

- tipo de scan;
- uso de índice;
- tiempo de ejecución;
- costo estimado;
- filas procesadas.

---

## 7. Comparación antes/después

| Motor | Antes | Después | Evidencia |
|---|---|---|---|
| PostgreSQL | `SEQ SCAN` en búsqueda por nombre | `BITMAP INDEX SCAN` usando índice trigram | `postgres_antes.png`, `postgres_despues.png` |
| MongoDB | Mayor volumen de documentos evaluados o etapas menos eficientes | Uso de índices, reducción de campos procesados y pipeline optimizado | Notebook MongoDB final |
| MongoDB pipeline | `$lookup` temprano | `$match` y `$project` antes del `$lookup` | Notebook MongoDB final |

---

## 8. Decisiones técnicas

1. Se usó PostgreSQL para estructuras transaccionales y analíticas con integridad, constraints, particionamiento e índices especializados.
2. Se usó MongoDB para catálogo flexible, atributos variables y métricas precalculadas.
3. Las reseñas se modelaron como colección externa para evitar documentos de producto demasiado grandes.
4. Se aplicó Computed Pattern para reducir recálculos frecuentes.
5. Se aplicó regla ESR en MongoDB para ordenar correctamente los campos del índice compuesto.
6. Se propuso sharding compuesto para balancear eficiencia de consulta y distribución de carga.
7. Se propuso replica set de tres nodos para alta disponibilidad.

---

## 9. Limitaciones

- Algunas métricas pueden variar entre ejecuciones por caché, tamaño de muestra y condiciones del entorno.
- El free tier de MongoDB Atlas no permite implementar sharding real.
- La simulación de sharding se documenta de forma teórica y con distribución simulada.
- Las evidencias PostgreSQL dependen del entorno de ejecución en Supabase/PostgreSQL.
- El notebook MongoDB debe entregarse ejecutado para conservar las salidas visibles.

---

## 10. Lecciones aprendidas

- Los índices deben diseñarse según los patrones reales de consulta.
- En MongoDB, el orden de los campos en un índice compuesto afecta el rendimiento.
- En PostgreSQL, las extensiones como `pg_trgm` y PostGIS permiten resolver casos especializados de búsqueda y geolocalización.
- Las evidencias con `EXPLAIN ANALYZE` y `executionStats` son claves para justificar mejoras.
- No toda optimización reduce tiempo en datasets pequeños, pero sí puede reducir costo esperado, cardinalidad o mantenimiento en escenarios productivos.
