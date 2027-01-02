from types import SimpleNamespace

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base
from app.orders import create_order, anonymize


def test_order_creation_does_not_require_age():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    data = {
        "customer": {
            "first_names": "Ana",
            "last_names": "Pérez",
            "email": "ana@example.com",
            "phone": "1112345678",
        },
        "address": {},
        "items": [{"product_id": "diptokill-bt-30cc", "quantity": 1}],
        "shipping_method": "caba_gba",
        "payment_method": "transferencia",
        "privacy_accepted": True,
    }

    with session_factory() as db:
        order, _ = create_order(db, SimpleNamespace(), data)
        assert order.age == 0


def test_anonymize_clears_legacy_age_value():
    order = SimpleNamespace(
        first_names="Ana",
        last_names="Pérez",
        email="ana@example.com",
        phone="1112345678",
        age=34,
        street="Calle 1",
        city="Ranelagh",
        province="Buenos Aires",
        postal_code="1886",
        notes="",
        anonymized=False,
    )

    anonymize(order)

    assert order.age == 0
