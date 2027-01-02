from __future__ import annotations

import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr

from .settings import Settings


class NotificationError(Exception):
    pass


def configured(s: Settings) -> bool:
    return bool(
        s.smtp_host
        and s.smtp_user
        and s.smtp_password
        and s.smtp_from
        and s.order_notification_email
    )


def _send(s: Settings, message: EmailMessage) -> None:
    if not configured(s):
        raise NotificationError("SMTP no está configurado.")

    context = ssl.create_default_context()
    try:
        if s.smtp_port == 465:
            server = smtplib.SMTP_SSL(s.smtp_host, s.smtp_port, timeout=20, context=context)
        else:
            server = smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=20)
        with server:
            if s.smtp_port != 465:
                server.starttls(context=context)
            server.login(s.smtp_user, s.smtp_password)
            refused = server.send_message(message)
            if refused:
                raise NotificationError("El servidor SMTP rechazó el destinatario.")
    except (OSError, smtplib.SMTPException) as exc:
        raise NotificationError("No se pudo enviar el aviso por email.") from exc


def send_order_email(s: Settings, order, subject: str) -> None:
    message = EmailMessage()
    message["Subject"] = f"{subject} — {order.code}"
    message["From"] = formataddr((s.company_name, s.smtp_from))
    message["To"] = s.order_notification_email

    items = "\n".join(
        f"- {item.quantity} x {item.name} (${item.unit_price:,} c/u)"
        for item in order.items
    )
    body = (
        f"Pedido: {order.code}\n"
        f"Estado: {order.status}\n"
        f"Cliente: {order.first_names} {order.last_names}\n"
        f"Email: {order.email}\n"
        f"Teléfono/WhatsApp: {order.phone}\n"
        f"Entrega: {order.street}, {order.city}, {order.province} ({order.postal_code})\n"
        f"Zona de envío: {order.shipping_method}\n"
        f"Productos:\n{items}\n"
        f"Subtotal: ${order.subtotal:,}\n"
        f"Descuento: -${order.discount:,}\n"
        f"Envío: ${order.shipping:,}\n"
        f"Total: ${order.total:,}\n"
        f"Pago: {order.payment_method}\n"
        f"Seguimiento PAQ.AR: {order.tracking_code or 'Pendiente de despacho'}\n"
    )
    message.set_content(body)
    _send(s, message)


def send_test_email(s: Settings) -> None:
    message = EmailMessage()
    message["Subject"] = "Prueba de notificaciones — DiptoKill"
    message["From"] = formataddr((s.company_name, s.smtp_from))
    message["To"] = s.order_notification_email
    message.set_content("La configuración SMTP de notificaciones está funcionando.")
    _send(s, message)
