from __future__ import annotations

from .settings import Settings


def configured(s: Settings) -> bool:
    return bool(s.smtp_host and s.smtp_user and s.smtp_password)


def send_order_email(s: Settings, order, subject: str) -> None:
    """Envía email de notificación de pedido. Placeholder: integrar con SMTP real."""
    if not configured(s):
        print(f"[notify] SMTP no configurado. Se habría enviado: {subject} para pedido {order.code}")
        return
    # Aquí iría la lógica real de envío por SMTP (smtplib) o integración con un servicio de email
    print(f"[notify] Email enviado: {subject} -> {order.email} (pedido {order.code})")