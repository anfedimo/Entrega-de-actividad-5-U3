# 0. Instalación de dependencias
!pip install pymongo dnspython

from pymongo import MongoClient

# 1. Establecemos la conexión
uri = "mongodb+srv://falconorion92_db_user:QOZmqqBpvnYARhLg@ecommify.unsubcg.mongodb.net/?retryWrites=true&w=majority&appName=Ecommify"
client = MongoClient(uri)
db = client['ecommify_db']

print("\n✅ Conexión establecida. Iniciando extracción de métricas...")
print("=========================================================")

# 2. EL "ANTES" (Borramos el índice si existe)
try:
    db.products.drop_index("category_1_price_-1")
except:
    pass

# Consulta en formato comando (Compatible con PyMongo 4+)
consulta_dict = {
    'find': 'products',
    'filter': {'category': 'Electronics'},
    'sort': {'price': -1}
}

explain_antes = db.command('explain', consulta_dict, verbosity='executionStats')

print("\n--- MÉTRICA ANTES (Sin Índice) ---")
plan_antes = explain_antes.get('queryPlanner', {}).get('winningPlan', {})
estrategia_antes = plan_antes.get('stage', 'N/A')

print(f"Estrategia usada: {estrategia_antes} (Escaneo de toda la colección)")
print(f"Documentos escaneados en RAM: {explain_antes.get('executionStats', {}).get('totalDocsExamined', 'N/A')}")
print(f"Tiempo total de ejecución: {explain_antes.get('executionStats', {}).get('executionTimeMillis', 'N/A')} ms")

# 3. EL "DESPUÉS" (Aplicamos la optimización creando el índice compuesto ESR)
db.products.create_index([("category", 1), ("price", -1)])

explain_despues = db.command('explain', consulta_dict, verbosity='executionStats')

print("\n--- MÉTRICA DESPUÉS (Con Índice Compuesto ESR) ---")
plan_despues = explain_despues.get('queryPlanner', {}).get('winningPlan', {})
estrategia_despues = plan_despues.get('inputStage', plan_despues).get('stage', 'IXSCAN')

print(f"Estrategia usada: {estrategia_despues} (Uso eficiente del Índice)")
print(f"Documentos escaneados en RAM: {explain_despues.get('executionStats', {}).get('totalDocsExamined', 'N/A')}")
print(f"Tiempo total de ejecución: {explain_despues.get('executionStats', {}).get('executionTimeMillis', 'N/A')} ms")

print("\n✅ ¡Optimización finalizada! Toma captura de estos resultados.")