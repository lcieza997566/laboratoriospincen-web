from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

CATALOG_PATH = Path(__file__).resolve().parent.parent / "data" / "catalog.json"


class QuoteError(Exception):
    pass


@dataclass
class Line:
    product_id: str
    name: str
    unit_price: int
    quantity: int
    total: int


@dataclass
class Quote:
    lines: list[Line]
    subtotal: int
    shipping: int
    discount: int
    discount_pct: int
    total: int
    free_shipping: bool
    bottles: int


def load_catalog() -> dict[str, Any]:
    if CATALOG_PATH.exists():
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    # Catálogo por defecto (fallback si no hay archivo)
    return {
        "show_list_price": True,
        "volume_discounts": [{"min_quantity": 10, "percent": 20}, {"min_quantity": 100, "percent": 30}],
        "products": [
            {
                "id": "diptokill-bt-30cc",
                "name": "DiptoKill-Bt® Gotero 30 cc",
                "description": "Biolarvicida a base de Bacillus thuringiensis israelensis (B.t.i H-14) para control de larvas de mosquito Aedes aegypti.",
                "transfer_price": 8500,
                "mercadopago_price": 9500,
                "category": "biolarvicidas",
                "stock": 5000,
                "active": True,
            },
            {
                "id": "diptokill-bt-100cc",
                "name": "DiptoKill-Bt® Gotero 100 cc",
                "description": "Biolarvicida a base de Bacillus thuringiensis israelensis (B.t.i H-14) para control de larvas de mosquito Aedes aegypti.",
                "transfer_price": 12000,
                "mercadopago_price": 15000,
                "category": "biolarvicidas",
                "stock": 500,
                "active": True,
            },
        ],
        "shipping_methods": {
            "caba_gba": {"name": "Envío AMBA", "cost": 8000},
            "interior": {"name": "Envío al resto del país", "cost": 15000},
        },
    }


def _get_product(cat: dict[str, Any], product_id: str) -> dict[str, Any] | None:
    for p in cat.get("products", []):
        if p["id"] == product_id:
            return p
    return None


def quote(
    items: list[dict],
    shipping_method: str = "caba_gba",
    payment_method: str = "transferencia",
    stock_by_product: Mapping[str, int] | None = None,
) -> Quote:
    cat = load_catalog()
    lines: list[Line] = []
    subtotal = 0
    bottles = 0
    quantities: dict[str, int] = {}

    for item in items:
        product_id = item["product_id"]
        qty = int(item["quantity"])
        if qty < 1:
            raise QuoteError("La cantidad debe ser mayor que cero.")
        quantities[product_id] = quantities.get(product_id, 0) + qty

    for product_id, qty in quantities.items():
        product = _get_product(cat, product_id)
        if product is None:
            raise QuoteError(f"Producto no encontrado: {product_id}")
        if not product.get("active", True):
            raise QuoteError(f"Producto no disponible: {product_id}")
        available = (stock_by_product or {}).get(product_id, product.get("stock", 0))
        if available < qty:
            raise QuoteError(f"Stock insuficiente para {product['name']} (disponible: {available})")

        if payment_method == "transferencia":
            unit_price = int(product["transfer_price"])
        elif payment_method == "mercadopago":
            unit_price = int(product["mercadopago_price"])
        else:
            raise QuoteError("Método de pago no válido.")
        total = unit_price * qty
        lines.append(Line(product_id=product_id, name=product["name"], unit_price=unit_price, quantity=qty, total=total))
        subtotal += total
        bottles += qty

    shipping_cfg = cat.get("shipping_methods", {}).get(shipping_method, {})
    if not shipping_cfg:
        raise QuoteError("Zona de envío no válida.")
    shipping = int(shipping_cfg["cost"])
    discount_pct = max(
        (int(tier["percent"]) for tier in cat.get("volume_discounts", []) if bottles >= int(tier["min_quantity"])),
        default=0,
    )
    discount = subtotal * discount_pct // 100
    total = subtotal + shipping - discount

    return Quote(
        lines=lines,
        subtotal=subtotal,
        shipping=shipping,
        discount=discount,
        discount_pct=discount_pct,
        total=total,
        free_shipping=False,
        bottles=bottles,
    )