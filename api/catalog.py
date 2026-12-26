import json
import os


def handler(request):
    """Catálogo de productos (requiere X-API-Key)."""
    # Verificar API key
    api_key = request.get("headers", {}).get("X-API-Key", "")
    expected_key = os.environ.get("APP_API_KEY", "")
    if not expected_key or api_key != expected_key:
        return {
            "statusCode": 401,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "No autorizado"}),
        }

    # Cargar catálogo desde archivo JSON
    catalog_path = os.path.join(os.path.dirname(__file__), "..", "apps", "api", "data", "catalog.json")
    try:
        with open(catalog_path, "r", encoding="utf-8") as f:
            cat = json.load(f)
    except FileNotFoundError:
        # Catálogo por defecto
        cat = {
            "show_list_price": True,
            "free_shipping_over": 15000,
            "shipping": 2500,
            "transfer_discount_pct": 10,
            "products": [
                {
                    "id": "diptokill-bt-30cc",
                    "name": "DiptoKill-Bt® Gotero 30 cc",
                    "description": "Biolarvicida a base de Bacillus thuringiensis israelensis (B.t.i H-14)",
                    "price": 8500,
                    "list_price": 9500,
                    "category": "biolarvicidas",
                    "stock": 500,
                    "active": True,
                }
            ],
            "shipping_methods": {
                "caba_gba": {"name": "Envío CABA y GBA", "cost": 2500, "free_over": 15000},
                "interior": {"name": "Envío al interior", "cost": 4500, "free_over": 25000},
            },
        }

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(cat),
    }