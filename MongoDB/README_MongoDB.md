# MongoDB — Optimización de rendimiento Ecommify/Olist

## Objetivo

Esta carpeta contiene la implementación MongoDB de la Entrega 2 de la Unidad 5.  
El objetivo es optimizar el rendimiento del catálogo de productos de Ecommify mediante índices, aggregation pipelines, validación de esquema, estrategias de sharding, replica sets y monitoreo.

## Archivos

| Archivo | Descripción |
|---|---|
| `Actividad_5_MongoDB_Optimizacion_Ecommify_COMPLETO.ipynb` | Notebook principal con la implementación completa y salidas ejecutadas |
| `01_indexes_and_aggregation.py` | Script con índices, consultas optimizadas, explain y aggregation pipeline |
| `02_json_schema_validation.py` | Script con validación JSON Schema para `products` y `reviews` |
| `README_MongoDB.md` | Documentación de la implementación MongoDB |

## Colecciones

### `products`

Colección principal del catálogo de productos.

Campos principales:

| Campo | Descripción |
|---|---|
| `_id` | Identificador del producto |
| `name` | Nombre normalizado del producto |
| `category.original` | Categoría original del dataset |
| `category.english` | Categoría traducida al inglés |
| `price` | Precio promedio del producto |
| `specifications` | Subdocumento flexible con atributos técnicos |
| `computed_metrics` | Métricas precalculadas del producto |

### `reviews`

Colección externa de reseñas.

La relación entre productos y reseñas se maneja mediante referencia:

```text
products._id -> reviews.product_id
```

Campos principales:

| Campo | Descripción |
|---|---|
| `_id` | Identificador compuesto de reseña y producto |
| `review_id` | Identificador original de la reseña |
| `product_id` | Referencia al producto |
| `order_id` | Orden asociada |
| `score` | Calificación de la reseña |
| `title` | Título de la reseña |
| `message` | Comentario de la reseña |

## Patrones de diseño aplicados

### Attribute Pattern

Se aplica en el campo `specifications`, donde se agrupan atributos variables del producto como peso, dimensiones, cantidad de fotos y longitudes de texto.

Esto evita crear columnas o campos rígidos para cada posible característica del producto.

### Computed Pattern

Se aplica en `computed_metrics`, donde se almacenan métricas precalculadas:

- `total_units_sold`
- `average_price`
- `total_revenue`
- `seller_count`
- `reviews_count`
- `average_rating`

Esto reduce el costo de recalcular métricas frecuentes en consultas analíticas.

### Extended Reference Pattern

La colección `reviews` mantiene una referencia hacia `products` mediante `product_id`.  
Esto evita embeber todas las reseñas dentro del producto, lo cual podría generar documentos demasiado grandes y afectar el rendimiento.

### Bucket Pattern

Para escenarios productivos de alto volumen, se propone agrupar métricas históricas por período, por ejemplo ventas o reseñas por mes.  
Esto permitiría reducir el número de documentos procesados en análisis temporales.

Ejemplo conceptual:

```json
{
  "product_id": "abc123",
  "period": "2024-01",
  "total_reviews": 120,
  "average_score": 4.6,
  "total_units_sold": 380
}
```

## Índices implementados

### Índice compuesto ESR

```python
[
    ("category.english", 1),
    ("computed_metrics.total_units_sold", -1),
    ("price", 1)
]
```

Aplicación de regla ESR:

| Componente | Campo |
|---|---|
| Equality | `category.english` |
| Sort | `computed_metrics.total_units_sold` |
| Range | `price` |

Optimiza consultas de catálogo donde se filtra por categoría, se ordena por unidades vendidas y se limita por rango de precio.

### Índice parcial

```python
[
    ("computed_metrics.average_rating", -1),
    ("computed_metrics.total_units_sold", -1)
]
```

Con filtro parcial:

```python
{
    "computed_metrics.total_units_sold": {"$gt": 0}
}
```

Este índice se enfoca en productos con ventas registradas, reduciendo el tamaño del índice frente a indexar todos los documentos.

### Índice de texto

```python
[
    ("name", "text"),
    ("category.english", "text")
]
```

Permite búsqueda full-text sobre nombre y categoría del producto.

La consulta fue validada con el término:

```text
perfumery
```

## Aggregation pipeline optimizado

El pipeline optimizado incluye:

- `$match`
- `$project`
- `$lookup`
- `$unwind`
- `$addFields`
- `$group`
- `$sort`
- `$limit`

La optimización consiste en aplicar primero `$match` y `$project` para reducir el volumen de documentos y campos antes de ejecutar el `$lookup` contra `reviews`.

También se usa:

```python
allowDiskUse=True
```

para soportar pipelines analíticos de mayor tamaño.

## Validación de rendimiento

La validación se realiza mediante:

```python
db.command("explain", ..., verbosity="executionStats")
```

y medición de tiempo promedio de ejecución para el aggregation pipeline.

Métricas observadas:

- `executionTimeMillis`
- `totalDocsExamined`
- `totalKeysExamined`
- `nReturned`
- tiempo promedio del pipeline
- mejora porcentual

## JSON Schema validation

Se creó el script:

```text
02_json_schema_validation.py
```

Este script define validaciones para:

- `products`
- `reviews`

La validación se configura con:

```python
validationLevel="moderate"
validationAction="warn"
```

Esto permite documentar reglas de estructura sin bloquear datos históricos cargados previamente.

## Sharding teórico

Shard key propuesta:

```javascript
{ "category.english": 1, "_id": "hashed" }
```

Justificación:

- `category.english` mantiene afinidad con consultas frecuentes por categoría.
- `_id` con hash ayuda a distribuir documentos de forma más uniforme.
- Se reduce el riesgo de hotspots cuando una categoría concentra muchos productos.

El notebook incluye una simulación de distribución en tres shards.

## Replica set teórico

Se propone un replica set de tres nodos:

| Nodo | Rol | Zona |
|---|---|---|
| Nodo 1 | Primary | AZ-1 |
| Nodo 2 | Secondary | AZ-2 |
| Nodo 3 | Secondary | AZ-3 |

Esta configuración permite alta disponibilidad, failover automático y separación de lecturas analíticas hacia nodos secundarios.

## Read/Write Concern

| Operación | Read Preference | Read Concern | Write Concern |
|---|---|---|---|
| Actualización de producto | primary | majority | majority |
| Lectura de catálogo | secondaryPreferred | local | No aplica |
| Consulta antes de compra | primary | majority | No aplica |
| Creación de review | No aplica | No aplica | w:1 |
| Métricas analíticas | secondary | local | No aplica |

## Monitoreo

Se documentan las siguientes herramientas de MongoDB Atlas:

- Performance Advisor
- Slow Query Log
- Query Profiler
- Index Usage Stats
- Metrics Dashboard

También se consulta `$indexStats` para revisar contadores de uso de índices.

## Ejecución

Configurar variables de entorno:

```bash
export MONGODB_URI="mongodb+srv://<usuario>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority"
export MONGODB_DATABASE="ecommify_optimization"
```

Ejecutar script de índices y pipeline:

```bash
python MongoDB/01_indexes_and_aggregation.py
```

Ejecutar validación JSON Schema:

```bash
python MongoDB/02_json_schema_validation.py
```

## Evidencia principal

La evidencia principal de MongoDB es el notebook:

```text
Actividad_5_MongoDB_Optimizacion_Ecommify_COMPLETO.ipynb
```

Este notebook contiene la ejecución completa, tablas comparativas y resultados de optimización.
