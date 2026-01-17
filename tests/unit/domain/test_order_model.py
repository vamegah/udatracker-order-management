from udatracker.domain.models.order import Order


def test_order_init():
    o = Order(id=1, customer_id=1, product_ids=[1,2], total=100.0)
    assert o.id == 1
    assert o.total == 100.0
