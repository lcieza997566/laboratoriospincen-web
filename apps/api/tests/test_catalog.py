from app.catalog import quote


def test_prices_depend_on_payment_method_and_shipments_are_fixed():
    transfer = quote(
        [{"product_id": "diptokill-bt-30cc", "quantity": 1}],
        "caba_gba",
        "transferencia",
        {"diptokill-bt-30cc": 5000},
    )
    mercadopago = quote(
        [{"product_id": "diptokill-bt-30cc", "quantity": 1}],
        "interior",
        "mercadopago",
        {"diptokill-bt-30cc": 5000},
    )

    assert transfer.lines[0].unit_price == 8500
    assert transfer.shipping == 8000
    assert transfer.total == 16500
    assert mercadopago.lines[0].unit_price == 9500
    assert mercadopago.shipping == 15000
    assert mercadopago.total == 24500


def test_volume_discounts_apply_to_products_but_not_shipping():
    ten_units = quote(
        [{"product_id": "diptokill-bt-30cc", "quantity": 10}],
        "caba_gba",
        "transferencia",
        {"diptokill-bt-30cc": 5000},
    )
    one_hundred_units = quote(
        [{"product_id": "diptokill-bt-30cc", "quantity": 100}],
        "interior",
        "mercadopago",
        {"diptokill-bt-30cc": 5000},
    )

    assert (ten_units.discount_pct, ten_units.discount, ten_units.total) == (20, 17000, 76000)
    assert (one_hundred_units.discount_pct, one_hundred_units.discount, one_hundred_units.total) == (
        30,
        285000,
        680000,
    )


def test_100cc_uses_its_own_prices_and_stock():
    quote_100cc = quote(
        [{"product_id": "diptokill-bt-100cc", "quantity": 1}],
        "caba_gba",
        "mercadopago",
        {"diptokill-bt-100cc": 500},
    )

    assert quote_100cc.lines[0].unit_price == 15000
    assert quote_100cc.total == 23000
