"""
Actividad 5 - Unidad 5
JSON Schema validation para MongoDB - Ecommify/Olist.

Este script documenta y aplica una validación de esquema para la colección products.
Cubre el requisito de JSON Schema validation solicitado para una implementación
MongoDB más robusta.

Modelo:
- products._id
- category.english
- specifications como Attribute Pattern
- computed_metrics como métricas precalculadas
"""

import os
from pymongo import MongoClient
from pprint import pprint


MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("MONGODB_DATABASE", "ecommify_optimization")

if not MONGODB_URI:
    raise ValueError(
        "Debe configurar la variable de entorno MONGODB_URI antes de ejecutar este script."
    )

client = MongoClient(MONGODB_URI)
db = client[DATABASE_NAME]


products_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "_id",
            "name",
            "category",
            "price",
            "specifications",
            "computed_metrics",
        ],
        "properties": {
            "_id": {
                "bsonType": "string",
                "description": "Identificador del producto proveniente del dataset Olist.",
            },
            "name": {
                "bsonType": "string",
                "description": "Nombre normalizado del producto.",
            },
            "category": {
                "bsonType": "object",
                "required": ["original", "english"],
                "properties": {
                    "original": {
                        "bsonType": ["string", "null"],
                        "description": "Categoría original en portugués.",
                    },
                    "english": {
                        "bsonType": ["string", "null"],
                        "description": "Categoría traducida al inglés.",
                    },
                },
            },
            "price": {
                "bsonType": ["double", "int", "long"],
                "minimum": 0,
                "description": "Precio promedio calculado desde order_items.",
            },
            "specifications": {
                "bsonType": "object",
                "description": "Attribute Pattern para atributos variables del producto.",
                "properties": {
                    "name_length": {"bsonType": ["int", "long", "null"]},
                    "description_length": {"bsonType": ["int", "long", "null"]},
                    "photos_quantity": {"bsonType": ["int", "long", "null"]},
                    "weight_g": {"bsonType": ["int", "long", "double", "null"]},
                    "length_cm": {"bsonType": ["int", "long", "double", "null"]},
                    "height_cm": {"bsonType": ["int", "long", "double", "null"]},
                    "width_cm": {"bsonType": ["int", "long", "double", "null"]},
                },
            },
            "computed_metrics": {
                "bsonType": "object",
                "description": "Computed Pattern para evitar recálculos frecuentes.",
                "required": [
                    "total_units_sold",
                    "average_price",
                    "total_revenue",
                    "seller_count",
                    "reviews_count",
                    "average_rating",
                ],
                "properties": {
                    "total_units_sold": {"bsonType": ["int", "long"]},
                    "average_price": {"bsonType": ["double", "int", "long"]},
                    "total_revenue": {"bsonType": ["double", "int", "long"]},
                    "seller_count": {"bsonType": ["int", "long"]},
                    "reviews_count": {"bsonType": ["int", "long"]},
                    "average_rating": {"bsonType": ["double", "int", "long", "null"]},
                },
            },
        },
    }
}


reviews_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "_id",
            "review_id",
            "product_id",
            "order_id",
            "score",
        ],
        "properties": {
            "_id": {
                "bsonType": "string",
                "description": "Identificador compuesto de review y producto.",
            },
            "review_id": {
                "bsonType": "string",
                "description": "Identificador original de la reseña.",
            },
            "product_id": {
                "bsonType": "string",
                "description": "Referencia hacia products._id.",
            },
            "order_id": {
                "bsonType": "string",
                "description": "Orden asociada a la reseña.",
            },
            "score": {
                "bsonType": ["int", "long"],
                "minimum": 1,
                "maximum": 5,
                "description": "Calificación de la reseña.",
            },
            "title": {
                "bsonType": ["string", "null"],
            },
            "message": {
                "bsonType": ["string", "null"],
            },
        },
    }
}


def apply_validator(collection_name, validator):
    db.command(
        "collMod",
        collection_name,
        validator=validator,
        validationLevel="moderate",
        validationAction="warn",
    )


print("Aplicando JSON Schema validation en products...")
apply_validator("products", products_validator)

print("Aplicando JSON Schema validation en reviews...")
apply_validator("reviews", reviews_validator)

print("Validaciones configuradas correctamente.")

print("\nConfiguración products:")
pprint(db.command("listCollections", filter={"name": "products"})["cursor"]["firstBatch"][0])

print("\nConfiguración reviews:")
pprint(db.command("listCollections", filter={"name": "reviews"})["cursor"]["firstBatch"][0])