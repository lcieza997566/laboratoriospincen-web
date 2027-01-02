import json
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import main, orders
from app.models import Base, Event


def make_order_session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def create_test_order(db):
    orders.initialize_inventory(db)
    order, _ = orders.create_order(
        db,
        SimpleNamespace(),
        {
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
        },
    )
    db.commit()
    return order


def test_retrying_order_notification_recovers_failed_alert(monkeypatch):
    db = make_order_session()
    order = create_test_order(db)
    db.add(
        Event(
            anon_id="server",
            name="order_notification_failed",
            props=json.dumps({"order_code": order.code, "subject": "Pedido nuevo"}),
        )
    )
    db.commit()
    sent = []
    monkeypatch.setattr(main.notify, "send_order_email", lambda _settings, target, _subject: sent.append(target.code))

    result = main.dashboard_retry_order_notification(order.code, db, SimpleNamespace(), None)

    assert result == {"sent": True, "order_code": order.code}
    assert sent == [order.code]
    assert db.scalar(select(Event).where(Event.name == "order_notification_failed")) is None
    assert db.scalar(select(Event).where(Event.name == "order_notification_recovered")) is not None
    db.close()


def test_failed_order_notification_retry_remains_visible(monkeypatch):
    db = make_order_session()
    order = create_test_order(db)

    def fail_send(*_args):
        raise main.notify.NotificationError("SMTP unavailable")

    monkeypatch.setattr(main.notify, "send_order_email", fail_send)

    with pytest.raises(HTTPException) as error:
        main.dashboard_retry_order_notification(order.code, db, SimpleNamespace(), None)

    assert error.value.status_code == 503
    event = db.scalar(select(Event).where(Event.name == "order_notification_failed"))
    assert json.loads(event.props)["order_code"] == order.code
    db.close()
