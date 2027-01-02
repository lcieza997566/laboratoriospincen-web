from __future__ import annotations

import hashlib
import hmac
from typing import Any

import httpx

from .models import Order
from .settings import Settings


class MercadoPagoError(Exception):
    pass


class MercadoPagoClient:
    def __init__(self, s: Settings):
        self.access_token = s.mp_access_token
        self.public_base_url = s.public_base_url.rstrip("/")
        self.api_base_url = s.api_base_url.rstrip("/")
        self.base_url = "https://api.mercadopago.com"

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.access_token}", "Content-Type": "application/json"}

    def create_preference(self, order: Order) -> dict[str, Any]:
        subtotal = int(getattr(order, "subtotal", sum(i.unit_price * i.quantity for i in order.items)))
        discount = int(getattr(order, "discount", 0))
        discounted_subtotal = subtotal - discount
        base_totals = [i.unit_price * i.quantity for i in order.items]
        discounted_totals = [
            total * discounted_subtotal // subtotal if subtotal else total
            for total in base_totals
        ]
        remainder = discounted_subtotal - sum(discounted_totals)
        for index in range(remainder):
            discounted_totals[index] += 1

        items = [
            {
                "title": f"{item.name} ({item.quantity} un.)"[:120],
                "quantity": 1,
                "unit_price": discounted_total,
                "currency_id": "ARS",
            }
            for item, discounted_total in zip(order.items, discounted_totals)
        ]
        # Shipping cost as separate item if not free
        if order.shipping > 0:
            items.append({
                "title": "Envío",
                "quantity": 1,
                "unit_price": order.shipping,
                "currency_id": "ARS",
            })

        payload = {
            "items": items,
            "external_reference": order.code,
            "notification_url": f"{self.api_base_url}/webhooks/mercadopago",
            "back_urls": {
                "success": f"{self.public_base_url}/pago/exito?pedido={order.code}",
                "pending": f"{self.public_base_url}/pago/pendiente?pedido={order.code}",
                "failure": f"{self.public_base_url}/pago/error?pedido={order.code}",
            },
            "auto_return": "approved",
            "statement_descriptor": "DIPTOKILLBT",
        }

        with httpx.Client(timeout=30.0) as client:
            resp = client.post(f"{self.base_url}/checkout/preferences", json=payload, headers=self._headers())
            if resp.status_code >= 400:
                raise MercadoPagoError(f"Mercado Pago error {resp.status_code}: {resp.text[:200]}")
            return resp.json()

    def get_payment(self, payment_id: str) -> dict[str, Any]:
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(f"{self.base_url}/v1/payments/{payment_id}", headers=self._headers())
            if resp.status_code >= 400:
                raise MercadoPagoError(f"Mercado Pago error {resp.status_code}: {resp.text[:200]}")
            return resp.json()

    @staticmethod
    def apply_payment(order: Order, payment: dict[str, Any]) -> str:
        status = payment.get("status", "")
        order.mp_payment_id = str(payment.get("id", ""))
        if status == "approved":
            order.status = "pagado"
            from datetime import datetime
            order.paid_at = datetime.utcnow()
            return "pagado"
        elif status in ("in_process", "in_mediation"):
            order.status = "pago_pendiente"
            return "pendiente"
        else:
            order.status = "pago_pendiente"
            order.payment_note = f"Estado MP: {status}"
            return "pendiente"

    @staticmethod
    def verify_signature(webhook_secret: str, x_signature: str, x_request_id: str, data_id: str) -> bool:
        """Verifica la firma del webhook de Mercado Pago (versión simplificada)."""
        if not x_signature or not data_id:
            return False
        # MercadoPago envía ts y v1 en el header x-signature: ts=...,v1=...
        try:
            parts = dict(pair.split("=", 1) for pair in x_signature.split(","))
            ts = parts.get("ts", "")
            v1 = parts.get("v1", "")
        except ValueError:
            return False
        manifest = f"id:{data_id};request-id:{x_request_id};ts:{ts};"
        h = hmac.new(webhook_secret.encode("utf-8"), manifest.encode("utf-8"), hashlib.sha256).hexdigest()
        return hmac.compare_digest(h, v1)