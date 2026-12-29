"""
Punto de entrada único para todas las rutas de API en Vercel.
Enruta las peticiones a los módulos correspondientes.
"""
import json
import os
import sys
from urllib.parse import urlparse, parse_qs

# Agregar el directorio api al path para importar los módulos
sys.path.insert(0, os.path.dirname(__file__))

from health import handler as health_handler
from catalog import handler as catalog_handler
from quote import handler as quote_handler
from orders import handler as orders_handler
from order import handler as order_handler
from mercadopago import handler as mercadopago_handler


def _parse_path(path):
    """Extrae el segmento de ruta después de /api/."""
    if path.startswith("/api/"):
        return path[5:]  # remover /api/
    return path


def _get_query_params(query_string):
    """Convierte query string en diccionario."""
    if not query_string:
        return {}
    return parse_qs(query_string)


def handler(request):
    """
    Handler principal que enruta peticiones a los módulos específicos.
    Vercel llama a esta función para todas las rutas bajo /api/.
    """
    method = request.get("method", "GET")
    path = request.get("path", "/")
    query_string = request.get("query", "") or ""
    headers = request.get("headers", {}) or {}
    body = request.get("body", "") or ""

    # Parsear ruta
    route_path = _parse_path(path)
    query_params = _get_query_params(query_string)

    # Construir request normalizado para los handlers
    normalized_request = {
        "method": method,
        "path": path,
        "query": query_params,
        "headers": headers,
        "body": body,
    }

    # Enrutar según la ruta
    if route_path == "health" or route_path == "":
        return health_handler(normalized_request)

    elif route_path == "catalog":
        return catalog_handler(normalized_request)

    elif route_path == "quote":
        return quote_handler(normalized_request)

    elif route_path == "orders":
        return orders_handler(normalized_request)

    elif route_path.startswith("order"):
        # /api/order?code=XXXX
        return order_handler(normalized_request)

    elif route_path == "mercadopago":
        return mercadopago_handler(normalized_request)

    # Ruta no encontrada
    return {
        "statusCode": 404,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps({"error": "Endpoint no encontrado", "path": path}),
    }