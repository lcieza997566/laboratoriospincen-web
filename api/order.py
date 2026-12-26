import json
import os
import hashlib
import secrets

from db import get_connection


def _hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def handler(request):
    """Ver pedido específico (requiere X-API-Key + X-Order-Token)."""
    api_key = request.get("headers", {}).get("X-API-Key", "")
    order_token = request.get("headers", {}).get("X-Order-Token", "")
    expected_key = os.environ.get("APP_API_KEY", "")

    if not expected_key or api_key != expected_key:
        return {
            "statusCode": 401,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "No autorizado"}),
        }

    # Obtener código de la orden desde query string
    query = request.get("query", {}) or {}
    code = query.get("code", "")

    if not code:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Código de pedido requerido"}),
        }

    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM orders WHERE code = %s", (code.upper(),))
        order = cur.fetchone()

        if not order:
            return {
                "statusCode": 404,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Pedido no encontrado"}),
            }

        # Verificar token
        if not secrets.compare_digest(_hash_token(order_token), order["access_token_hash"]):
            return {
                "statusCode": 404,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Pedido no encontrado"}),
            }

        # Obtener items
        cur.execute("SELECT product_id, name, unit_price, quantity FROM order_items WHERE order_id = %s", (order["id"],))
        items = cur.fetchall()

        conn.close()

    except Exception as e:
        if conn:
            conn.close()
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Error interno: {str(e)}"}),
        }

    payment_info = {
        "method": order["payment_method"],
        "amount": order["total"],
    }
    if order["payment_method"] == "transferencia":
        payment_info["alias"] = os.environ.get("PAYMENT_ALIAS", "")
        payment_info["holder"] = os.environ.get("COMPANY_NAME", "Laboratorios Pincen S.A.")
        payment_info["reference"] = order["code"]

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "code": order["code"],
            "status": order["status"],
            "total": order["total"],
            "subtotal": order["subtotal"],
            "shipping": order["shipping"],
            "transfer_discount": order["transfer_discount"],
            "payment_method": order["payment_method"],
            "items": [{"name": i["name"], "quantity": i["quantity"], "unit_price": i["unit_price"]} for i in items],
            "tracking_code": order["tracking_code"],
            "created_at": order["created_at"].isoformat() if order["created_at"] else None,
            "payment": payment_info,
        }),
    }