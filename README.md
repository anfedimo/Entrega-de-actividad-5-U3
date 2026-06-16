# Entrega 2 — Unidad 5

## Optimización de rendimiento en PostgreSQL y MongoDB para Ecommify/Olist

### Integrantes

- ANDRES FERNANDO DIAZ MORENO
- CARLOS ALBERTO AREVALO MARTINEZ
- LUIS ALFREDO GONZALEZ MERCADO
- ANDRES CAMILO LOPEZ CASTRO

---

## Objetivo

Este repositorio contiene la Entrega 2 de la Unidad 5, enfocada en la implementación y optimización de bases de datos PostgreSQL y MongoDB para el caso Ecommify/Olist.

La entrega incluye:

- implementación PostgreSQL/Supabase;
- implementación MongoDB Atlas;
- optimización con índices;
- análisis de rendimiento antes/después;
- aggregation pipelines;
- particionamiento;
- sharding y replica set teórico;
- monitoreo;
- evidencias;
- documento técnico;
- guion de video.

---

## Estructura del repositorio

```text
.
├── README.md
├── Documento_Tecnico_Entrega_2.md
├── Guion_Video_Entrega_2.md
├── MongoDB/
│   ├── Actividad_5_MongoDB_Optimizacion_Ecommify_COMPLETO.ipynb
│   ├── 01_indexes_and_aggregation.py
│   ├── 02_json_schema_validation.py
│   └── README_MongoDB.md
├── PostgreSQL/
│   ├── 01_schema_and_optimization.sql
│   ├── 02_queries_before_after.sql
│   └── README_PostgreSQL.md
└── evidencias/
    ├── README.md
    ├── mongo_optimizacion.png
    ├── postgres_antes.png
    └── postgres_despues.png
```

---

## PostgreSQL / Supabase

La implementación PostgreSQL se encuentra en la carpeta:

```text
PostgreSQL/
```

Incluye:

- modelo relacional alineado a Ecommify/Olist;
- tablas de productos, clientes, vendedores y ventas;
- constraints;
- tipos avanzados `JSONB` y `TEXT[]`;
- extensión `pg_trgm`;
- extensión `postgis`;
- índices B-tree, GIN, GiST y BRIN;
- particionamiento declarativo por fecha;
- consultas `EXPLAIN ANALYZE` antes/después.

Archivos principales:

| Archivo | Descripción |
|---|---|
| `PostgreSQL/01_schema_and_optimization.sql` | Script principal de creación, carga de datos, índices y validación |
| `PostgreSQL/02_queries_before_after.sql` | Consultas para evidenciar mejoras antes/después |
| `PostgreSQL/README_PostgreSQL.md` | Documentación específica de PostgreSQL |

---

## MongoDB Atlas

La implementación MongoDB se encuentra en la carpeta:

```text
MongoDB/
```

Incluye:

- modelo documental para catálogo de productos;
- colección `products`;
- colección `reviews`;
- relación `products._id -> reviews.product_id`;
- índices compuestos aplicando regla ESR;
- índice parcial;
- índice de texto;
- aggregation pipeline optimizado;
- `allowDiskUse=True`;
- validación con `executionStats`;
- JSON Schema validation;
- sharding teórico;
- replica set teórico;
- estrategias Read/Write Concern;
- monitoreo con `$indexStats`.

Archivos principales:

| Archivo | Descripción |
|---|---|
| `MongoDB/Actividad_5_MongoDB_Optimizacion_Ecommify_COMPLETO.ipynb` | Notebook principal ejecutado |
| `MongoDB/01_indexes_and_aggregation.py` | Script de índices, explain y pipeline |
| `MongoDB/02_json_schema_validation.py` | Script de validación JSON Schema |
| `MongoDB/README_MongoDB.md` | Documentación específica de MongoDB |

---

## Evidencias

La carpeta:

```text
evidencias/
```

contiene capturas y documentación de resultados.

| Archivo | Descripción |
|---|---|
| `postgres_antes.png` | Evidencia PostgreSQL antes de optimización |
| `postgres_despues.png` | Evidencia PostgreSQL después de optimización |
| `mongo_optimizacion.png` | Evidencia visual MongoDB |
| `README.md` | Explicación de las evidencias |

La evidencia principal de MongoDB está en el notebook ejecutado.

---

## Documento técnico

El documento técnico principal se encuentra en:

```text
Documento_Tecnico_Entrega_2.md
```

Incluye:

1. resumen ejecutivo;
2. contexto Ecommify/Olist;
3. implementación PostgreSQL;
4. implementación MongoDB;
5. sharding, replica set y consistencia;
6. monitoreo;
7. comparación antes/después;
8. decisiones técnicas;
9. limitaciones;
10. lecciones aprendidas.

---

## Guion del video

El guion para la demostración se encuentra en:

```text
Guion_Video_Entrega_2.md
```

Está estructurado para una presentación de 5 a 10 minutos.

---

## Ejecución PostgreSQL

En Supabase o PostgreSQL local, ejecutar:

```sql
-- Desde SQL Editor o consola psql
\i PostgreSQL/01_schema_and_optimization.sql
\i PostgreSQL/02_queries_before_after.sql
```

En Supabase, los scripts pueden copiarse directamente al SQL Editor.

---

## Ejecución MongoDB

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

También puede ejecutarse directamente el notebook:

```text
MongoDB/Actividad_5_MongoDB_Optimizacion_Ecommify_COMPLETO.ipynb
```

---

## Notas de seguridad

Las credenciales reales no deben subirse al repositorio.

Para MongoDB se recomienda usar:

```bash
MONGODB_URI
```

como variable de entorno.

Los scripts usan placeholders o variables de entorno para evitar exponer contraseñas.

---

## Resultado esperado

La entrega demuestra:

- diseño avanzado en PostgreSQL;
- uso de extensiones y tipos nativos avanzados;
- optimización con índices especializados;
- particionamiento;
- modelado documental en MongoDB;
- patrones de diseño documental;
- validación JSON Schema;
- aggregation pipelines optimizados;
- evidencias cuantitativas antes/después;
- documentación reproducible;
- preparación de video de demostración.
