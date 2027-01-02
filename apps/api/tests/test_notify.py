from types import SimpleNamespace

import pytest

from app import notify
from app.settings import Settings


class FakeSMTP:
    def __init__(self, *_args, **_kwargs):
        self.message = None

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return None

    def starttls(self, **_kwargs):
        pass

    def login(self, _user, _password):
        pass

    def send_message(self, message):
        self.message = message
        return {}


def test_order_notifications_send_to_company_instead_of_customer(monkeypatch):
    fake_smtp = FakeSMTP()
    monkeypatch.setattr(notify.smtplib, "SMTP", lambda *_args, **_kwargs: fake_smtp)
    settings = Settings(
        _env_file=None,
        smtp_host="smtp.example.com",
        smtp_user="sender@example.com",
        smtp_password="secret",
        smtp_from="sender@example.com",
    )
    order = SimpleNamespace(
        code="DK-1234",
        status="nuevo",
        first_names="Ana",
        last_names="Pérez",
        email="customer@example.com",
        phone="1112345678",
        street="Calle 1",
        city="Ranelagh",
        province="Buenos Aires",
        postal_code="1886",
        shipping_method="caba_gba",
        items=[SimpleNamespace(quantity=2, name="DiptoKill 30 cc", unit_price=8500)],
        subtotal=17000,
        discount=0,
        shipping=8000,
        total=25000,
        payment_method="transferencia",
        tracking_code=None,
    )

    notify.send_order_email(settings, order, "Pedido nuevo")

    assert fake_smtp.message["To"] == "info@laboratoriospincen.com.ar"
    assert "customer@example.com" in fake_smtp.message.get_content()
    assert "$25,000" in fake_smtp.message.get_content()


def test_order_notification_fails_explicitly_without_smtp():
    settings = Settings(_env_file=None)

    with pytest.raises(notify.NotificationError, match="SMTP no está configurado"):
        notify.send_test_email(settings)
