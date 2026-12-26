import json
import os


def handler(request):
    """Cotizar carrito (requiere X-API-Key)."""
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

    items = body.get("items", [])
    shipping_method = body.get("shipping_method", "caba_gba")
    payment_method = body.get("payment_method", "transferencia")

    # Cargar catálogo
    catalog_path = os.path.join(os.path.dirname(__file__), "..", "apps", "api", "data", "catalog.json")
    try:
        with open(catalog_path, "r", encoding="utf-8") as f:
            cat = json.load(f)
    except FileNotFoundError:
        cat = {
            "shipping": 2500,
            "free_shipping_over": 15000,
            "transfer_discount_pct": 10,
            "shipping_methods": {
                "caba_gba": {"cost": 2500, "free_over": 15000},
                "interior": {"cost": 4500, "free_over": 25000},
            },
            "products": [
                {"id": "diptokill-bt-30cc", "name": "DiptoKill-Bt® Gotero 30 cc", "price": 8500, "stock": 500, "active": True}
            ],
        }

    # Buscar productos
    products = {p["id"]: p for p in cat.get("products", [])}

    lines = []
    subtotal = 0
    bottles = 0
    errors = []

    for item in items:
        pid = item.get("product_id")
        qty = int(item.get("quantity", 1))
        product = products.get(pid)

        if not product:
            errors.append(f"Producto no encontrado: {pid}")
            continue
        if not product.get("active", True):
            errors.append(f"Producto no disponible: {product['name']}")
            continue
        if product.get("stock", 0) < qty:
            errors.append(f"Stock insuficiente para {product['name']}")
            continue

        unit_price = int(product["price"])
        total = unit_price * qty
        lines.append({
            "product_id": pid,
            "name": product["name"],
            "unit_price": unit_price,
            "quantity": qty,
            "total": total,
        })
        subtotal += total
        bottles += qty

    if errors:
        return {
            "statusCode": 422,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"message": "Revisá los datos del pedido.", "errors": errors}),
        }

    # Calcular envío
    shipping_cfg = cat.get("shipping_methods", {}).get(shipping_method, {})
    shipping_cost = int(shipping_cfg.get("cost", cat.get("shipping", 2500)))
    free_over = int(shipping_cfg.get("free_over", cat.get("free_shipping_over", 15000)))
    free_shipping = subtotal >= free_over
    shipping = 0 if free_shipping else shipping_cost

    # Descuento por transferencia
    discount_pct = int(cat.get("transfer_discount_pct", 10))
    transfer_discount = int(subtotal * discount_pct / 100) if payment_method == "transferencia" else 0

    total = subtotal + shipping - transfer_discount

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "lines": lines,
            "subtotal": subtotal,
            "shipping": shipping,
            "transfer_discount": transfer_discount,
            "total": total,
            "free_shipping": free_shipping,
            "bottles": bottles,
            "free_shipping_over": free_over,
        }),
    }