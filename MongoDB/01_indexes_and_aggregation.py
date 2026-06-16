import pprint
from pymongo import MongoClient

# Asegúrate de conectar tu cliente antes de correr esto
# client = MongoClient("TU_URI_AQUI")
# db = client['ecommify_db']

print("=== 1. CREACIÓN DE ÍNDICES AVANZADOS ===")

# A. Índice Compuesto usando Regla ESR (Equality, Sort, Range)
db.products.create_index([("category", 1), ("price", -1)])

# B. Índice Parcial (Ahorra RAM indexando solo productos top)
db.products.create_index(
    [("computed_metrics.average_rating", 1)],
    partialFilterExpression={"computed_metrics.average_rating": {"$gte": 4.5}}
)

# C. Índice de Texto (Para búsquedas Full-Text Search)
db.products.create_index([("name", "text")])

print("✅ Índices compuestos, parciales y de texto creados en Atlas.\n")


print("=== 2. AGGREGATION PIPELINE ANALÍTICO COMPLEJO (6 ETAPAS) ===")
# Cumple requisito: Mínimo 5 stages ($match, $lookup, $unwind, $group, $sort, $project)
pipeline_analitico = [
    # 1. $match (Equality filter)
    {"$match": {"category": "Electronics"}},

    # 2. $lookup (JOIN con la colección de reviews externa)
    {"$lookup": {
        "from": "reviews",
        "localField": "reviews",
        "foreignField": "_id",
        "as": "review_data"
    }},

    # 3. $unwind (Aplanamos el arreglo para procesar matemáticamente)
    {"$unwind": "$review_data"},

    # 4. $group (Agregación matemática para obtener promedios reales)
    {"$group": {
        "_id": "$name",
        "promedio_real_calculado": {"$avg": "$review_data.rating"},
        "ventas_totales": {"$first": "$computed_metrics.total_units_sold"}
    }},

    # 5. $sort (Ordenamiento descendente)
    {"$sort": {"promedio_real_calculado": -1}},

    # 6. $project (Proyección final formateada)
    {"$project": {
        "_id": 0,
        "Producto": "$_id",
        "Promedio_Estrellas": {"$round": ["$promedio_real_calculado", 2]},
        "Ventas": "$ventas_totales"
    }},

    {"$limit": 5}
]

print("Resultados del Pipeline:")
for doc in db.products.aggregate(pipeline_analitico):
    print(doc)

print("\n=== 3. EXPLAIN EXECUTION STATS (EVIDENCIA CUANTITATIVA) ===")
# Extraemos el plan de ejecución detallado para justificar las mejoras de latencia
evidencia = db.command('aggregate', 'products', pipeline=pipeline_analitico, explain=True)

# Imprimimos la métrica clave para tomar el pantallazo
print("\n[MÉTRICAS CLAVE DE EJECUCIÓN PARA EL INFORME]")
pprint.pprint(evidencia.get('serverInfo', 'Sin serverInfo'))
# Dependiendo de tu versión de MongoDB, busca 'executionTimeMillis' en el diccionario 'evidencia'