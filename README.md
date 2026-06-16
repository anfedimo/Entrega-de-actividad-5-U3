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
  * `01_indexes_and_aggregation.py`: Script de optimización que implementa índices (Compuestos, Parciales, de Texto) y un *Aggregation Pipeline* analítico complejo de 6 etapas.
  * `02_performance_metrics_extraction.py`: Script diseñado exclusivamente para la extracción de métricas de rendimiento (`executionStats`).
* `PostgreSQL/`:
  * `01_schema_and_optimization.sql`: Script DDL que consolida tablas con tipos de datos avanzados (`JSONB`, `Arrays`), implementa particionamiento declarativo por rango de fechas, e indexación GIN con la extensión `pg_trgm`.
* `evidencias/`:
  * Directorio que almacena las capturas de pantalla de los planes de ejecución que validan la reducción de latencia.

## 3. Instrucciones de Setup
1. **PostgreSQL:** Ejecutar el archivo `01_schema_and_optimization.sql` directamente en el SQL Editor de Supabase.
2. **MongoDB:** Abrir un entorno de ejecución de Python (como Google Colab), instalar las dependencias (`pymongo`, `dnspython`) e inicializar los scripts dentro del directorio `MongoDB/` configurando la URI de Atlas.

## 4. Estrategia de Optimización: PostgreSQL
Para optimizar el módulo transaccional relacional, se implementaron las siguientes técnicas:
* **Tipos Nativos y Extensiones:** Uso de columnas `JSONB` para atributos polimórficos de productos y activación de la extensión `pg_trgm` para habilitar búsquedas Full-Text altamente eficientes.
* **Particionamiento Declarativo:** La tabla transaccional de ventas (`sales_pg`) fue particionada por rangos (RANGE) trimestrales, reduciendo la superficie de escaneo en consultas históricas.
* **Índices Especializados:** Se integraron índices `GIN` y trigramas para acelerar búsquedas en cadenas de texto.

### 📊 Evidencia de Mejora en PostgreSQL
**Antes de la optimización:** El motor realizaba un escaneo secuencial lento (`SEQ SCAN`), leyendo más de 50,000 registros.
![PostgreSQL Antes](evidencias/postgres_antes.png)

**Después de la optimización:** Al implementar el índice GIN, el motor realiza un escaneo de mapa de bits (`BITMAP INDEX SCAN`), reduciendo el tiempo de latencia en más del 99%.
![PostgreSQL Después](evidencias/postgres_despues.png)

## 5. Estrategia de Optimización: MongoDB
Para soportar el módulo analítico y el catálogo flexible, el diseño NoSQL fue escalado con:
* **Índices Estratégicos:** Se implementó un índice compuesto bajo la regla ESR (*Equality, Sort, Range*), además de un índice parcial enfocado exclusivamente en productos con alta calificación, optimizando el consumo de memoria.
* **Aggregation Pipeline:** Se diseñó un flujo analítico complejo que incluye operadores de cruce y transformación de datos (`$match`, `$lookup`, `$unwind`, `$group`, `$sort`, `$project`) optimizando el uso de memoria en el motor analítico.

### 📊 Evidencia de Mejora en MongoDB
Al evaluar el plan de ejecución con `executionStats`, se demostró una reducción contundente en el escaneo de documentos en RAM, pasando de un `COLLSCAN` (Escaneo de colección completa) a un `IXSCAN` (Escaneo por índice eficiente), disminuyendo el tiempo de ejecución de 7ms a tan solo 1ms.

![MongoDB Optimización](evidencias/mongo_optimizacion.png)

---
*Documentación construida para la Unidad 5 del curso Diseño y Optimización de Bases de Datos.*