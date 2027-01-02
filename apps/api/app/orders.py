from __future__ import annotations

import hashlib
import secrets
from datetime import datetime
from typing import Any
from urllib.parse import quote

from sqlalchemy import select, update
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from . import catalog
from .models import InventoryItem, Order, OrderItem
from .settings import Settings


class OrderError(Exception):
    def __init__(self, errors: dict[str, str]):
        self.errors = errors
        super().__init__(str(errors))


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_code() -> str:
    return f"DK-{secrets.token_hex(4).upper()}"


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def initialize_inventory(db: Session) -> None:
    products = catalog.load_catalog().get("products", [])
    if db.get_bind().dialect.name == "sqlite":
        for product in products:
            db.execute(
                sqlite_insert(InventoryItem)
                .values(product_id=product["id"], quantity=int(product.get("stock", 0)))
                .on_conflict_do_nothing(index_elements=[InventoryItem.product_id])
            )
    else:
        for product in products:
            if db.get(InventoryItem, product["id"]) is None:
                db.add(InventoryItem(product_id=product["id"], quantity=int(product.get("stock", 0))))
    db.commit()


def stock_snapshot(db: Session) -> dict[str, int]:
    return {item.product_id: item.quantity for item in db.scalars(select(InventoryItem))}


def reserve_stock(db: Session, lines: list[catalog.Line]) -> None:
    for line in lines:
        result = db.execute(
            update(InventoryItem)
            .where(InventoryItem.product_id == line.product_id, InventoryItem.quantity >= line.quantity)
            .values(quantity=InventoryItem.quantity - line.quantity, updated_at=datetime.utcnow())
        )
        if result.rowcount != 1:
            db.rollback()
            raise OrderError({"items": f"Stock insuficiente para {line.name}."})


def create_order(db: Session, s: Settings, data: dict[str, Any]) -> tuple[Order, str]:
    errors: dict[str, str] = {}

    customer = data.get("customer", {})
    address = data.get("address", {})
    items = data.get("items", [])

    # Validaciones básicas
    if not customer.get("first_names", "").strip():
        errors["first_names"] = "El nombre es obligatorio."
    if not customer.get("last_names", "").strip():
        errors["last_names"] = "El apellido es obligatorio."
    if not customer.get("email", "").strip():
        errors["email"] = "El email es obligatorio."
    if not customer.get("phone", "").strip():
        errors["phone"] = "El teléfono es obligatorio."
    if not items:
        errors["items"] = "El carrito no puede estar vacío."
    if not data.get("privacy_accepted", False):
        errors["privacy_accepted"] = "Debés aceptar los términos y condiciones."

    if errors:
        raise OrderError(errors)

    # Cotizar
    try:
        q = catalog.quote(
            items,
            data.get("shipping_method", "caba_gba"),
            data.get("payment_method", "transferencia"),
            stock_snapshot(db),
        )
    except catalog.QuoteError as exc:
        raise OrderError({"items": str(exc)}) from exc

    reserve_stock(db, q.lines)
    code = generate_code()
    token = generate_token()
    access_token_hash = hash_token(token)

    order = Order(
        code=code,
        access_token_hash=access_token_hash,
        first_names=customer["first_names"].strip(),
        last_names=customer["last_names"].strip(),
        # Keep the legacy non-null SQLite column; zero means age was not collected.
        age=int(customer.get("age") or 0),
        email=customer["email"].strip().lower(),
        phone=customer["phone"].strip(),
        street=address.get("street", "").strip(),
        city=address.get("city", "").strip(),
        province=address.get("province", "").strip(),
        postal_code=address.get("postal_code", "").strip(),
        notes=data.get("notes", "").strip(),
        privacy_accepted=bool(data.get("privacy_accepted", False)),
        reminders_opt_in=bool(data.get("reminders_opt_in", False)),
        shipping_method=data.get("shipping_method", "caba_gba"),
        payment_method=data.get("payment_method", "transferencia"),
        subtotal=q.subtotal,
        shipping=q.shipping,
        discount=q.discount,
        total=q.total,
        bottles=q.bottles,
        stock_reserved=True,
        stock_managed=True,
        status="nuevo" if data.get("payment_method") != "mercadopago" else "pago_pendiente",
        created_at=datetime.utcnow(),
    )
    db.add(order)
    db.flush()

    for line in q.lines:
        db.add(OrderItem(
            order_id=order.id,
            product_id=line.product_id,
            name=line.name,
            unit_price=line.unit_price,
            quantity=line.quantity,
        ))

    db.commit()
    db.refresh(order)
    return order, token


def update_order_status(db: Session, order: Order, status: str) -> None:
    cancelled = {"cancelado", "anulado"}
    was_cancelled = order.status in cancelled
    will_be_cancelled = status in cancelled

    if order.stock_managed and order.stock_reserved and not was_cancelled and will_be_cancelled:
        for item in order.items:
            db.execute(
                update(InventoryItem)
                .where(InventoryItem.product_id == item.product_id)
                .values(quantity=InventoryItem.quantity + item.quantity, updated_at=datetime.utcnow())
            )
        order.stock_reserved = False
    elif order.stock_managed and not order.stock_reserved and was_cancelled and not will_be_cancelled:
        for item in order.items:
            result = db.execute(
                update(InventoryItem)
                .where(InventoryItem.product_id == item.product_id, InventoryItem.quantity >= item.quantity)
                .values(quantity=InventoryItem.quantity - item.quantity, updated_at=datetime.utcnow())
            )
            if result.rowcount != 1:
                db.rollback()
                raise OrderError({"status": f"Stock insuficiente para reactivar {order.code}."})
        order.stock_reserved = True

    order.status = status
    if status == "pagado":
        order.paid_at = datetime.utcnow()


def anonymize(order: Order) -> None:
    """Derecho de supresión: elimina datos personales, conserva importes para contabilidad."""
    order.first_names = "[ANONIMIZADO]"
    order.last_names = "[ANONIMIZADO]"
    order.email = ""
    order.phone = ""
    order.age = 0
    order.street = ""
    order.city = ""
    order.province = ""
    order.postal_code = ""
    order.notes = ""
    order.anonymized = True


def whatsapp_url(order: Order, s: Settings) -> str:
    items_text = "\n".join(f"{i.quantity}x {i.name}" for i in order.items)
    message = (
        f"Hola! Quisiera consultar por mi pedido {order.code} de DiptoKill-Bt®.\n"
        f"Nombre: {order.first_names} {order.last_names}\n"
        f"Tel: {order.phone}\n"
        f"Email: {order.email}\n"
        f"Dirección: {order.street}, {order.city}, {order.province} {order.postal_code}\n"
        f"Productos:\n{items_text}\n"
        f"Total: ${order.total}\n"
        f"Método de pago: {order.payment_method}"
    )
    return f"https://wa.me/{s.whatsapp_number}?text={quote(message)}"