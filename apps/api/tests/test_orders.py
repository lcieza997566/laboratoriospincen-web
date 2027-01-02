from types import SimpleNamespace

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, InventoryItem
from app.orders import create_order, anonymize, initialize_inventory, update_order_status


def make_session_factory():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)


def test_order_creation_does_not_require_age_and_reserves_stock():
    session_factory = make_session_factory()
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
        initialize_inventory(db)
        order, _ = create_order(db, SimpleNamespace(), data)
        assert order.age == 0
        assert order.total == 16500
        assert order.discount == 0
        assert order.stock_reserved is True
        assert db.get(InventoryItem, "diptokill-bt-30cc").quantity == 4999


def test_cancelling_and_reactivating_order_restores_and_reserves_stock():
    session_factory = make_session_factory()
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
        initialize_inventory(db)
        order, _ = create_order(db, SimpleNamespace(), data)
        update_order_status(db, order, "cancelado")
        db.commit()
        assert db.get(InventoryItem, "diptokill-bt-30cc").quantity == 5000

        update_order_status(db, order, "pagado")
        db.commit()
        assert order.stock_reserved is True
        assert db.get(InventoryItem, "diptokill-bt-30cc").quantity == 4999
        assert order.paid_at is not None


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
