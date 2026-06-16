"""
Actividad 5 - Unidad 5
Optimización de rendimiento en MongoDB para Ecommify/Olist.

Este script resume la lógica principal del notebook:
Actividad_5_MongoDB_Optimizacion_Ecommify_COMPLETO.ipynb

Modelo usado:
- products._id -> reviews.product_id
- category.english
- reviews.score
- computed_metrics.total_units_sold
- computed_metrics.average_rating
- computed_metrics.total_revenue
"""

import os
import time
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pprint import pprint


MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("MONGODB_DATABASE", "ecommify_optimization")

if not MONGODB_URI:
    raise ValueError(
        "Debe configurar la variable de entorno MONGODB_URI antes de ejecutar este script."
    )

client = MongoClient(MONGODB_URI)
db = client[DATABASE_NAME]

products_collection = db["products"]
reviews_collection = db["reviews"]


def extract_execution_stats(explain_result):
    stats = explain_result.get("executionStats", {})
    return {
        "executionTimeMillis": stats.get("executionTimeMillis"),
        "totalDocsExamined": stats.get("totalDocsExamined"),
        "totalKeysExamined": stats.get("totalKeysExamined"),
        "nReturned": stats.get("nReturned"),
    }


def print_section(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


print_section("Validación de colecciones")
print("Products:", products_collection.count_documents({}))
print("Reviews:", reviews_collection.count_documents({}))


# ============================================================
# 1. Índice compuesto ESR
# Equality: category.english
# Sort: computed_metrics.total_units_sold
# Range: price
# ============================================================

print_section("Índice compuesto ESR")

query_catalog = {
    "category.english": "health_beauty",
    "price": {"$gte": 20, "$lte": 150},
}

catalog_command = {
    "find": "products",
    "filter": query_catalog,
    "projection": {
        "_id": 1,
        "name": 1,
        "category": 1,
        "price": 1,
        "computed_metrics.total_units_sold": 1,
    },
    "sort": {
        "computed_metrics.total_units_sold": -1,
    },
}

explain_before_compound = db.command(
    "explain",
    catalog_command,
    verbosity="executionStats",
)

stats_before_compound = extract_execution_stats(explain_before_compound)

try:
    products_collection.drop_index("idx_category_units_price")
except Exception:
    pass

products_collection.create_index(
    [
        ("category.english", ASCENDING),
        ("computed_metrics.total_units_sold", DESCENDING),
        ("price", ASCENDING),
    ],
    name="idx_category_units_price",
)

explain_after_compound = db.command(
    "explain",
    catalog_command,
    verbosity="executionStats",
)

stats_after_compound = extract_execution_stats(explain_after_compound)

print("Antes índice compuesto ESR:")
pprint(stats_before_compound)

print("Después índice compuesto ESR:")
pprint(stats_after_compound)


# ============================================================
# 2. Índice parcial
# Subconjunto: productos con ventas registradas
# ============================================================

print_section("Índice parcial")

query_partial = {
    "computed_metrics.total_units_sold": {"$gt": 0},
    "computed_metrics.average_rating": {"$gte": 4},
}

partial_command = {
    "find": "products",
    "filter": query_partial,
    "projection": {
        "_id": 1,
        "name": 1,
        "computed_metrics.total_units_sold": 1,
        "computed_metrics.average_rating": 1,
    },
    "sort": {
        "computed_metrics.average_rating": -1,
    },
}

explain_before_partial = db.command(
    "explain",
    partial_command,
    verbosity="executionStats",
)

stats_before_partial = extract_execution_stats(explain_before_partial)

try:
    products_collection.drop_index("idx_partial_sold_rating")
except Exception:
    pass

products_collection.create_index(
    [
        ("computed_metrics.average_rating", DESCENDING),
        ("computed_metrics.total_units_sold", DESCENDING),
    ],
    name="idx_partial_sold_rating",
    partialFilterExpression={
        "computed_metrics.total_units_sold": {"$gt": 0},
    },
)

explain_after_partial = db.command(
    "explain",
    partial_command,
    verbosity="executionStats",
)

stats_after_partial = extract_execution_stats(explain_after_partial)

print("Antes índice parcial:")
pprint(stats_before_partial)

print("Después índice parcial:")
pprint(stats_after_partial)


# ============================================================
# 3. Índice de texto
# Búsqueda full-text sobre name y category.english
# ============================================================

print_section("Índice de texto")

try:
    products_collection.drop_index("idx_text_product_search")
except Exception:
    pass

products_collection.create_index(
    [
        ("name", TEXT),
        ("category.english", TEXT),
    ],
    name="idx_text_product_search",
)

query_text = {
    "$text": {
        "$search": "perfumery",
    },
}

text_command = {
    "find": "products",
    "filter": query_text,
    "projection": {
        "_id": 1,
        "name": 1,
        "category": 1,
        "score": {"$meta": "textScore"},
    },
    "sort": {
        "score": {"$meta": "textScore"},
    },
}

explain_after_text = db.command(
    "explain",
    text_command,
    verbosity="executionStats",
)

stats_after_text = extract_execution_stats(explain_after_text)

print("Después índice de texto:")
pprint(stats_after_text)


# ============================================================
# 4. Aggregation pipeline complejo
# Incluye:
# $match, $project, $lookup, $unwind, $addFields,
# $group, $sort, allowDiskUse=True
# ============================================================

print_section("Aggregation pipeline optimizado")

pipeline_complex_before = [
    {
        "$lookup": {
            "from": "reviews",
            "localField": "_id",
            "foreignField": "product_id",
            "as": "review_data",
        }
    },
    {
        "$unwind": {
            "path": "$review_data",
            "preserveNullAndEmptyArrays": True,
        }
    },
    {
        "$match": {
            "computed_metrics.total_units_sold": {"$gt": 0},
        }
    },
    {
        "$addFields": {
            "review_score": "$review_data.score",
        }
    },
    {
        "$group": {
            "_id": "$category.english",
            "products_count": {"$addToSet": "$_id"},
            "total_units_sold": {"$sum": "$computed_metrics.total_units_sold"},
            "total_revenue": {"$sum": "$computed_metrics.total_revenue"},
            "average_rating": {"$avg": "$review_score"},
        }
    },
    {
        "$project": {
            "_id": 0,
            "category": "$_id",
            "products_count": {"$size": "$products_count"},
            "total_units_sold": 1,
            "total_revenue": {"$round": ["$total_revenue", 2]},
            "average_rating": {"$round": ["$average_rating", 2]},
        }
    },
    {"$sort": {"total_revenue": -1}},
    {"$limit": 10},
]

pipeline_complex_after = [
    {
        "$match": {
            "computed_metrics.total_units_sold": {"$gt": 0},
        }
    },
    {
        "$project": {
            "_id": 1,
            "category.english": 1,
            "computed_metrics.total_units_sold": 1,
            "computed_metrics.total_revenue": 1,
        }
    },
    {
        "$lookup": {
            "from": "reviews",
            "localField": "_id",
            "foreignField": "product_id",
            "as": "review_data",
        }
    },
    {
        "$unwind": {
            "path": "$review_data",
            "preserveNullAndEmptyArrays": True,
        }
    },
    {
        "$addFields": {
            "review_score": "$review_data.score",
        }
    },
    {
        "$group": {
            "_id": "$category.english",
            "products_count": {"$addToSet": "$_id"},
            "total_units_sold": {"$sum": "$computed_metrics.total_units_sold"},
            "total_revenue": {"$sum": "$computed_metrics.total_revenue"},
            "average_rating": {"$avg": "$review_score"},
        }
    },
    {
        "$project": {
            "_id": 0,
            "category": "$_id",
            "products_count": {"$size": "$products_count"},
            "total_units_sold": 1,
            "total_revenue": {"$round": ["$total_revenue", 2]},
            "average_rating": {"$round": ["$average_rating", 2]},
        }
    },
    {"$sort": {"total_revenue": -1}},
    {"$limit": 10},
]


def measure_pipeline_execution(collection, pipeline, runs=5):
    times = []
    last_result = []

    for _ in range(runs):
        start = time.perf_counter()
        last_result = list(collection.aggregate(pipeline, allowDiskUse=True))
        end = time.perf_counter()
        times.append((end - start) * 1000)

    return {
        "runs": runs,
        "avg_execution_time_ms": round(sum(times) / len(times), 2),
        "min_execution_time_ms": round(min(times), 2),
        "max_execution_time_ms": round(max(times), 2),
        "nReturned": len(last_result),
    }


stats_pipeline_before = measure_pipeline_execution(
    products_collection,
    pipeline_complex_before,
)

stats_pipeline_after = measure_pipeline_execution(
    products_collection,
    pipeline_complex_after,
)

print("Pipeline base:")
pprint(stats_pipeline_before)

print("Pipeline optimizado:")
pprint(stats_pipeline_after)

before_time = stats_pipeline_before["avg_execution_time_ms"]
after_time = stats_pipeline_after["avg_execution_time_ms"]

if before_time > 0:
    improvement_pct = round(((before_time - after_time) / before_time) * 100, 2)
else:
    improvement_pct = None

print("Mejora porcentual pipeline:", improvement_pct, "%")


# ============================================================
# 5. Index usage stats
# ============================================================

print_section("Index usage stats")

index_usage_stats = list(
    products_collection.aggregate(
        [
            {"$indexStats": {}},
            {
                "$project": {
                    "name": 1,
                    "accesses.ops": 1,
                    "accesses.since": 1,
                }
            },
        ]
    )
)

pprint(index_usage_stats)


print_section("Índices disponibles en products")

for index in products_collection.list_indexes():
    pprint(index)