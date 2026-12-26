import json
import os
import hmac
import hashlib

from db import get_connection


def handler(request):
    """Webhook de Mercado Pago."""
    if request.get("method") != "POST":
        return {
            "statusCode": 405,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Método no permitido"}),
        }

    webhook_secret = os.environ.get("MP_WEBHOOK_SECRET", "")
    if not webhook_secret:
        return {
            "statusCode": 503,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Webhook no configurado"}),
        }

    # Verificar firma de Mercado Pago
    headers = request.get("headers", {}) or {}
    x_signature = headers.get("X-Signature", "") or headers.get("x-signature", "")
    x_request_id = headers.get("X-Request-Id", "") or headers.get("x-request-id", "")

    # Obtener data.id de query params o body
    query = request.get("query", {}) or {}
    data_id = query.get("data.id", "") or query.get("data_id", "")

    body_str = request.get("body", "") or ""
    try:
        body = json.loads(body_str) if body_str else {}
    except json.JSONDecodeError:
        body = {}

    if not data_id:
        data_id = str((body.get("data") or {}).get("id", ""))
    topic = query.get("type", "") or query.get("topic", "") or str(body.get("type", ""))

    # Verificar firma
    if x_signature and data_id:
        try:
            parts = dict(pair.split("=", 1) for pair in x_signature.split(","))
            ts = parts.get("ts", "")
            v1 = parts.get("v1", "")
            manifest = f"id:{data_id};request-id:{x_request_id};ts:{ts};"
            expected_sig = hmac.new(
                webhook_secret.encode("utf-8"),
                manifest.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()
            if not hmac.compare_digest(expected_sig, v1):
                return {
                    "statusCode": 401,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Firma inválida"}),
                }
        except (ValueError, AttributeError):
            return {
                "statusCode": 401,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Firma inválida"}),
            }

    if topic != "payment" or not data_id:
        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"ignored": True}),
        }

    # Consultar pago a Mercado Pago
    mp_access_token = os.environ.get("MP_ACCESS_TOKEN", "")
    if not mp_access_token:
        return {
            "statusCode": 503,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Mercado Pago no configurado"}),
        }

    import urllib.request

    try:
        req = urllib.request.Request(
            f"https://api.mercadopago.com/v1/payments/{data_id}",
            headers={"Authorization": f"Bearer {mp_access_token}"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            payment = json.loads(resp.read().decode())
    except Exception as e:
        return {
            "statusCode": 502,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)[:200]}),
        }

    # Actualizar orden en base de datos
    external_reference = str(payment.get("external_reference", "")).upper()
    payment_status = payment.get("status", "")

    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM orders WHERE code = %s", (external_reference,))
        order = cur.fetchone()

        if order:
            new_status = order["status"]
            paid_at = order["paid_at"]

            if payment_status == "approved":
                new_status = "pagado"
                from datetime import datetime, timezone
                paid_at = datetime.now(timezone.utc)
            elif payment_status in ("in_process", "in_mediation"):
                new_status = "pago_pendiente"

            cur.execute(
                "UPDATE orders SET status = %s, mp_payment_id = %s, paid_at = %s WHERE code = %s",
                (new_status, str(payment.get("id", "")), paid_at, external_reference),
            )
            conn.commit()

        conn.close()
    except Exception as e:
        if conn:
            conn.close()
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Error interno: {str(e)}"}),
        }

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"result": "processed"}),
    }