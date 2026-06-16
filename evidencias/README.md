# Evidencias — Entrega 2 Unidad 5

Esta carpeta contiene las evidencias visuales utilizadas para documentar las mejoras de rendimiento en PostgreSQL y MongoDB.

## Archivos

| Archivo | Motor | Descripción |
|---|---|---|
| `postgres_antes.png` | PostgreSQL | Evidencia de consulta antes de la optimización. Se observa lectura secuencial (`SEQ SCAN`) y mayor tiempo de ejecución. |
| `postgres_despues.png` | PostgreSQL | Evidencia de consulta después de crear el índice trigram. Se observa uso de índice (`BITMAP INDEX SCAN`) y reducción del tiempo de ejecución. |
| `mongo_optimizacion.png` | MongoDB | Evidencia visual de optimización MongoDB. La evidencia principal final se complementa con el notebook ejecutado de MongoDB. |

## Resumen de evidencias PostgreSQL

Las capturas de PostgreSQL muestran una mejora clara en la consulta por nombre de producto.

| Escenario | Plan observado | Resultado |
|---|---|---|
| Antes | `SEQ SCAN` | PostgreSQL revisa la tabla de forma secuencial. |
| Después | `BITMAP INDEX SCAN` usando `idx_products_name_trgm` | PostgreSQL utiliza el índice trigram para optimizar la búsqueda. |

Estas evidencias respaldan el uso de la extensión `pg_trgm` y el índice GIN con trigramas para búsquedas tipo `ILIKE`.

## Evidencia MongoDB

La evidencia principal de MongoDB corresponde al notebook:

```text
MongoDB/Actividad_5_MongoDB_Optimizacion_Ecommify_COMPLETO.ipynb
```

Ese notebook contiene:

- índices compuestos aplicando regla ESR;
- índice parcial;
- índice de texto;
- validación con `executionStats`;
- pipeline complejo optimizado;
- medición comparativa antes/después;
- sharding teórico;
- replica set;
- Read/Write Concern;
- monitoreo con `$indexStats`.

## Nota sobre métricas

Las métricas exactas pueden variar entre ejecuciones por el entorno, tamaño del dataset, caché y condiciones del motor. Por eso, las evidencias deben interpretarse junto con:

- planes de ejecución;
- documentos examinados;
- llaves examinadas;
- tiempo de ejecución;
- uso de índices;
- reducción de operaciones costosas.
