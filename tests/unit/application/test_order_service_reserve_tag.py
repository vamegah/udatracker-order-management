"""Unit tests for OrderService reservation behavior."""


def test_create_order_reserves_stock_with_order_id_tag():
    """Expect reserve_stock to be called with the final order id tag.

    This enforces that reservation uses the persisted order id, not a temporary tag.
    """
    from udatracker.application.services.order_service import OrderService

    class SpyProduct:
        def __init__(self, id):
            self.id = id
            self.name = "P"
            self.price = 5.0
            self.sku = "SKU"
            self.available_stock = 10
            self.reserve_calls = []

        def is_in_stock(self, qty):
            return qty <= self.available_stock

        def reserve_stock(self, qty, tag=None):
            self.reserve_calls.append((qty, tag))
            return True

    class DummyCustomer:
        def __init__(self, id):
            self.id = id

    class DummyOrderRepo:
        def add(self, order):
            return order

    class DummyCustomerRepo:
        def get_by_id(self, cid):
            return DummyCustomer(cid)

    class DummyProductRepo:
        def get_by_id(self, pid):
            return SpyProduct(pid)

    order_repo = DummyOrderRepo()
    customer_repo = DummyCustomerRepo()
    product_repo = DummyProductRepo()

    svc = OrderService(order_repo, customer_repo, product_repo)

    order_data = {
        "customer_id": 1,
        "items": [{"product_id": 1, "quantity": 1}],
        "shipping_address": "X",
    }

    order = svc.create_order(order_data)

    prod = product_repo.get_by_id(1)
    # Red: currently implementation reserves with a 'temp' tag; expect real order id
    assert any(tag == f"order_{order.id}" for (_q, tag) in prod.reserve_calls)
