from types import SimpleNamespace

from app.mercadopago import MercadoPagoClient


class FakeResponse:
    status_code = 201

    def json(self):
        return {"id": "preference-123"}


class FakeHttpClient:
    def __init__(self, **_kwargs):
        self.payload = None

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return None

    def post(self, _url, *, json, headers):
        self.payload = json
        return FakeResponse()


def test_preference_uses_site_for_return_urls_and_api_for_webhook(monkeypatch):
    fake_client = FakeHttpClient()
    monkeypatch.setattr("app.mercadopago.httpx.Client", lambda **kwargs: fake_client)
    client = MercadoPagoClient(
        SimpleNamespace(
            mp_access_token="test-token",
            public_base_url="https://institucional.laboratoriospincen.com.ar/",
            api_base_url="https://diptokill-api-production.up.railway.app/",
        )
    )
    order = SimpleNamespace(items=[], shipping=0, code="DK-123ABC")

    client.create_preference(order)

    assert fake_client.payload["notification_url"] == (
        "https://diptokill-api-production.up.railway.app/webhooks/mercadopago"
    )
    assert fake_client.payload["back_urls"] == {
        "success": "https://institucional.laboratoriospincen.com.ar/pago/exito?pedido=DK-123ABC",
        "pending": "https://institucional.laboratoriospincen.com.ar/pago/pendiente?pedido=DK-123ABC",
        "failure": "https://institucional.laboratoriospincen.com.ar/pago/error?pedido=DK-123ABC",
    }


def test_preference_includes_quantity_discount_and_fixed_shipping(monkeypatch):
    fake_client = FakeHttpClient()
    monkeypatch.setattr("app.mercadopago.httpx.Client", lambda **kwargs: fake_client)
    client = MercadoPagoClient(
        SimpleNamespace(
            mp_access_token="test-token",
            public_base_url="https://example.com",
            api_base_url="https://api.example.com",
        )
    )
    order = SimpleNamespace(
        items=[SimpleNamespace(name="DiptoKill 30 cc", quantity=2, unit_price=9500)],
        subtotal=19000,
        discount=3800,
        shipping=8000,
        code="DK-123ABC",
    )

    client.create_preference(order)

    assert fake_client.payload["items"] == [
        {
            "title": "DiptoKill 30 cc (2 un.)",
            "quantity": 1,
            "unit_price": 15200,
            "currency_id": "ARS",
        },
        {"title": "Envío", "quantity": 1, "unit_price": 8000, "currency_id": "ARS"},
    ]
