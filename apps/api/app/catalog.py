from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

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
    transfer_discount: int
    total: int
    free_shipping: bool
    bottles: int


def load_catalog() -> dict[str, Any]:
    if CATALOG_PATH.exists():
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    # Catálogo por defecto (fallback si no hay archivo)
    return {
        "show_list_price": True,
        "free_shipping_over": 15000,
        "shipping": 2500,
        "transfer_discount_pct": 10,
        "products": [
            {
                "id": "diptokill-bt-30cc",
                "name": "DiptoKill-Bt® Gotero 30 cc",
                "description": "Biolarvicida a base de Bacillus thuringiensis israelensis (B.t.i H-14) para control de larvas de mosquito Aedes aegypti.",
                "price": 8500,
                "list_price": 9500,
                "category": "biolarvicidas",
                "stock": 5000,
                "active": True,
            },
        ],
        "shipping_methods": {
            "caba_gba": {"name": "Envío CABA y GBA", "cost": 2500, "free_over": 15000},
            "interior": {"name": "Envío al interior", "cost": 4500, "free_over": 25000},
        },
    }


def _get_product(cat: dict[str, Any], product_id: str) -> dict[str, Any] | None:
    for p in cat.get("products", []):
        if p["id"] == product_id:
            return p
    return None


def quote(items: list[dict], shipping_method: str = "caba_gba", payment_method: str = "transferencia") -> Quote:
    cat = load_catalog()
    lines: list[Line] = []
    subtotal = 0
    bottles = 0

    for item in items:
        product_id = item["product_id"]
        qty = int(item["quantity"])
        product = _get_product(cat, product_id)
        if product is None:
            raise QuoteError(f"Producto no encontrado: {product_id}")
        if not product.get("active", True):
            raise QuoteError(f"Producto no disponible: {product_id}")
        if product.get("stock", 0) < qty:
            raise QuoteError(f"Stock insuficiente para {product['name']} (disponible: {product['stock']})")

        unit_price = int(product["price"])
        total = unit_price * qty
        lines.append(Line(product_id=product_id, name=product["name"], unit_price=unit_price, quantity=qty, total=total))
        subtotal += total
        bottles += qty

    shipping_cfg = cat.get("shipping_methods", {}).get(shipping_method, {})
    shipping_cost = int(shipping_cfg.get("cost", cat.get("shipping", 2500)))
    free_over = int(shipping_cfg.get("free_over", cat.get("free_shipping_over", 15000)))
    free_shipping = subtotal >= free_over
    shipping = 0 if free_shipping else shipping_cost

    transfer_discount_pct = int(cat.get("transfer_discount_pct", 10))
    transfer_discount = int(subtotal * transfer_discount_pct / 100) if payment_method == "transferencia" else 0

    total = subtotal + shipping - transfer_discount

    return Quote(
        lines=lines,
        subtotal=subtotal,
        shipping=shipping,
        transfer_discount=transfer_discount,
        total=total,
        free_shipping=free_shipping,
        bottles=bottles,
    )