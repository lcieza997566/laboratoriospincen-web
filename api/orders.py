import json
import os
import secrets
import hashlib
from datetime import datetime, timezone

from db import get_connection


def _generate_code():
    return f"DK-{secrets.token_hex(4).upper()}"


def _generate_token():
    return secrets.token_urlsafe(32)


def _hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def handler(request):
    """Crear pedido (requiere X-API-Key)."""
    # Verificar API key
    api_key = request.get("headers", {}).get("X-API-Key", "")
    expected_key = os.environ.get("APP_API_KEY", "")
    if not expected_key or api_key != expected_key:
        return {
            "statusCode": 401,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "No autorizado"}),
        }

    if request.get("method") != "POST":
        return {
            "statusCode": 405,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Método no permitido"}),
        }

    try:
        body = json.loads(request.get("body", "{}"))
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "JSON inválido"}),
        }

    customer = body.get("customer", {})
    address = body.get("address", {})
    items = body.get("items", [])

    # Validaciones
    errors = {}
    if not customer.get("first_names", "").strip():
        errors["first_names"] = "El nombre es obligatorio."
    if not customer.get("last_names", "").strip():
        errors["last_names"] = "El apellido es obligatorio."
    if not customer.get("email", "").strip():
        errors["email"] = "El email es obligatorio."
    if not customer.get("phone", "").strip():
        errors["phone"] = "El teléfono es obligatorio."
    if int(customer.get("age", 0)) < 18:
        errors["age"] = "Debés ser mayor de 18 años para comprar."
    if not items:
        errors["items"] = "El carrito no puede estar vacío."
    if not body.get("privacy_accepted", False):
        errors["privacy_accepted"] = "Debés aceptar los términos y condiciones."

    if errors:
        return {
            "statusCode": 422,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"message": "Revisá los datos del pedido.", "errors": errors}),
        }

    # Calcular totales desde items (reutilizar lógica simple)
    subtotal = 0
    bottles = 0
    line_items = []
    catalog_path = os.path.join(os.path.dirname(__file__), "..", "apps", "api", "data", "catalog.json")
    try:
        with open(catalog_path, "r", encoding="utf-8") as f:
            import json as _json
            cat = _json.load(f)
    except FileNotFoundError:
        cat = {"products": [], "shipping": 2500, "free_shipping_over": 15000, "transfer_discount_pct": 10}

    products = {p["id"]: p for p in cat.get("products", [])}
    shipping_method = body.get("shipping_method", "caba_gba")
    payment_method = body.get("payment_method", "transferencia")

    for item in items:
        pid = item.get("product_id")
        qty = int(item.get("quantity", 1))
        product = products.get(pid)
        if not product:
            continue
        unit_price = int(product["price"])
        total = unit_price * qty
        line_items.append({
            "product_id": pid,
            "name": product["name"],
            "unit_price": unit_price,
            "quantity": qty,
            "total": total,
        })
        subtotal += total
        bottles += qty

    shipping_cfg = cat.get("shipping_methods", {}).get(shipping_method, {})
    shipping_cost = int(shipping_cfg.get("cost", cat.get("shipping", 2500)))
    free_over = int(shipping_cfg.get("free_over", cat.get("free_shipping_over", 15000)))
    shipping = 0 if subtotal >= free_over else shipping_cost
    discount_pct = int(cat.get("transfer_discount_pct", 10))
    transfer_discount = int(subtotal * discount_pct / 100) if payment_method == "transferencia" else 0
    total = subtotal + shipping - transfer_discount

    # Generar códigos
    code = _generate_code()
    token = _generate_token()
    access_token_hash = _hash_token(token)

    # Insertar en base de datos
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                code VARCHAR(16) UNIQUE NOT NULL,
                access_token_hash VARCHAR(128) NOT NULL,
                first_names VARCHAR(100) NOT NULL,
                last_names VARCHAR(100) NOT NULL,
                age INTEGER NOT NULL,
                email VARCHAR(255) NOT NULL,
                phone VARCHAR(50) NOT NULL,
                street VARCHAR(255) DEFAULT '',
                city VARCHAR(100) DEFAULT '',
                province VARCHAR(100) DEFAULT '',
                postal_code VARCHAR(20) DEFAULT '',
                notes TEXT DEFAULT '',
                privacy_accepted BOOLEAN DEFAULT FALSE,
                reminders_opt_in BOOLEAN DEFAULT FALSE,
                shipping_method VARCHAR(50) DEFAULT '',
                payment_method VARCHAR(50) DEFAULT '',
                subtotal INTEGER DEFAULT 0,
                shipping INTEGER DEFAULT 0,
                transfer_discount INTEGER DEFAULT 0,
                total INTEGER DEFAULT 0,
                bottles INTEGER DEFAULT 0,
                status VARCHAR(30) DEFAULT 'nuevo',
                tracking_code VARCHAR(40),
                mp_preference_id VARCHAR(100),
                mp_init_point VARCHAR(400),
                mp_payment_id VARCHAR(100),
                payment_note TEXT,
                paid_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT NOW(),
                anonymized BOOLEAN DEFAULT FALSE
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id SERIAL PRIMARY KEY,
                order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
                product_id VARCHAR(100) NOT NULL,
                name VARCHAR(255) NOT NULL,
                unit_price INTEGER NOT NULL,
                quantity INTEGER NOT NULL
            )
        """)

        status = "nuevo" if payment_method != "mercadopago" else "pago_pendiente"

        cur.execute("""
            INSERT INTO orders (
                code, access_token_hash, first_names, last_names, age, email, phone,
                street, city, province, postal_code, notes, privacy_accepted,
                reminders_opt_in, shipping_method, payment_method, subtotal,
                shipping, transfer_discount, total, bottles, status, created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (
            code, access_token_hash,
            customer["first_names"].strip(),
            customer["last_names"].strip(),
            int(customer["age"]),
            customer["email"].strip().lower(),
            customer["phone"].strip(),
            address.get("street", "").strip(),
            address.get("city", "").strip(),
            address.get("province", "").strip(),
            address.get("postal_code", "").strip(),
            body.get("notes", "").strip(),
            bool(body.get("privacy_accepted", False)),
            bool(body.get("reminders_opt_in", False)),
            shipping_method,
            payment_method,
            subtotal,
            shipping,
            transfer_discount,
            total,
            bottles,
            status,
            datetime.now(timezone.utc),
        ))

        order_id = cur.fetchone()["id"]

        for item in line_items:
            cur.execute("""
                INSERT INTO order_items (order_id, product_id, name, unit_price, quantity)
                VALUES (%s, %s, %s, %s, %s)
            """, (order_id, item["product_id"], item["name"], item["unit_price"], item["quantity"]))

        conn.commit()

    except Exception as e:
        if conn:
            conn.rollback()
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Error interno: {str(e)}"}),
        }
    finally:
        if conn:
            conn.close()

    # Construir respuesta
    whatsapp_number = os.environ.get("WHATSAPP_NUMBER", "5491171102222")
    items_text = "%0A".join([f"{i['quantity']}x {i['name']}" for i in line_items])
    wa_msg = (
        f"Hola! Quisiera consultar por mi pedido {code} de DiptoKill-Bt®.%0A"
        f"Nombre: {customer['first_names']} {customer['last_names']}%0A"
        f"Tel: {customer['phone']}%0A"
        f"Email: {customer['email']}%0A"
        f"Productos:%0A{items_text}%0A"
        f"Total: ${total}%0A"
        f"Método de pago: {payment_method}"
    )
    whatsapp_url = f"https://wa.me/{whatsapp_number}?text={wa_msg}"

    payment_info = {
        "method": payment_method,
        "amount": total,
    }
    if payment_method == "transferencia":
        payment_info["alias"] = os.environ.get("PAYMENT_ALIAS", "")
        payment_info["holder"] = os.environ.get("COMPANY_NAME", "Laboratorios Pincen S.A.")
        payment_info["reference"] = code
    else:
        payment_info["checkout_url"] = None
        payment_info["note"] = None

    return {
        "statusCode": 201,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "code": code,
            "status": status,
            "total": total,
            "subtotal": subtotal,
            "shipping": shipping,
            "transfer_discount": transfer_discount,
            "payment_method": payment_method,
            "items": [{"name": i["name"], "quantity": i["quantity"], "unit_price": i["unit_price"]} for i in line_items],
            "tracking_code": None,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "payment": payment_info,
            "whatsapp_url": whatsapp_url,
            "access_token": token,
        }),
    }