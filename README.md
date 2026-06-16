# Optimización y Arquitectura de Rendimiento: PostgreSQL y MongoDB (Caso Ecommify)

**Maestría en Arquitectura de Software - Universidad de La Sabana**

**Autores:**
* **LUIS ALFREDO GONZALEZ MERCADO**
* **ANDRES FERNANDO DIAZ MORENO**
* **CARLOS ALBERTO AREVALO MARTINEZ**
* **ANDRES CAMILO LOPEZ CASTRO**

**Módulo:** Optimización de Rendimiento y Bases de Datos (Unidad 5)

---

## 1. Resumen Ejecutivo
Este repositorio consolida la implementación técnica avanzada y optimizada de los sistemas de bases de datos de *Ecommify*. Se integra una aproximación relacional (PostgreSQL en Supabase) y NoSQL (MongoDB Atlas), demostrando mediante evidencias cuantitativas las mejoras de rendimiento logradas a través de estrategias de particionamiento, indexación especializada (Regla ESR, GIN) y optimización de *Aggregation Pipelines*.

## 2. Estructura del Repositorio
El proyecto sigue una arquitectura modular y profesional, segmentada por motor de base de datos:

* `MongoDB/`:
  * `00_base_knowledge.ipynb`: Cuaderno heredado con la generación base del esquema flexible.
  * `01_indexes_and_aggregation.py`: Script de optimización que implementa índices (Compuestos, Parciales, de Texto) y un *Aggregation Pipeline* analítico complejo de 6 etapas.
* `PostgreSQL/`:
  * `01_schema_and_optimization.sql`: Script DDL que consolida tablas con tipos de datos avanzados (`JSONB`, `Arrays`), implementa particionamiento declarativo por rango de fechas, e indexación GIN con la extensión `pg_trgm`.
* `evidencias/`:
  * Carpeta que almacena las capturas de pantalla de los comandos `EXPLAIN ANALYZE` (Supabase) y `.explain("executionStats")` (MongoDB Atlas), validando las mejoras de latencia en milisegundos.

## 3. Instrucciones de Setup
1. **PostgreSQL:** Ejecutar el archivo `01_schema_and_optimization.sql` directamente en el SQL Editor de Supabase.
2. **MongoDB:** Abrir el entorno dinámico de Google Colab, asegurarse de contar con la URI de conexión de Atlas, e inicializar el *script* `01_indexes_and_aggregation.py` empleando la librería `pymongo`.

## 4. Estrategia de Optimización: PostgreSQL
Para optimizar el módulo transaccional relacional, se implementaron las siguientes técnicas:
* **Tipos Nativos y Extensiones:** Uso de columnas `JSONB` para atributos polimórficos de productos y activación de la extensión `pg_trgm` para habilitar búsquedas Full-Text altamente eficientes.
* **Particionamiento Declarativo:** La tabla transaccional de ventas (`sales_pg`) fue particionada por rangos (RANGE) trimestrales, reduciendo la superficie de escaneo en consultas históricas.
* **Índices Especializados:** Se integraron índices `GIN` y trigramas para acelerar búsquedas en estructuras JSON y cadenas de texto.

## 5. Estrategia de Optimización: MongoDB
Para soportar el módulo analítico y el catálogo flexible, el diseño NoSQL fue escalado con:
* **Índices Estratégicos:** Se implementó un índice compuesto bajo la regla ESR (*Equality, Sort, Range*), además de un índice parcial enfocado exclusivamente en productos con alta calificación, optimizando el consumo de RAM (WiredTiger Cache).
* **Aggregation Pipeline:** Se diseñó un flujo analítico complejo que incluye operadores de cruce y transformación de datos (`$match`, `$lookup`, `$unwind`, `$group`, `$sort`, `$project`) optimizando el uso de memoria en el motor analítico.

## 6. Evidencias de Rendimiento
Los análisis de `executionTimeMillis` e *Index Hit Ratios* que validan estas estrategias se encuentran documentados visualmente en la carpeta `/evidencias` y explicados al detalle en el documento formal en formato Word adjunto a la entrega.