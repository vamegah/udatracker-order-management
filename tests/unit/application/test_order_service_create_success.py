"""Unit tests for OrderService (create success path)."""

from decimal import Decimal
import pytest


def test_create_order_success_assigns_id_and_calculates_total():
    """Expect create_order to return an Order with assigned id and correct total."""
    from udatracker.application.services.order_service import OrderService

    class DummyProduct:
        def __init__(self, id, name, price, sku="SKU1"):
            self.id = id
            self.name = name
            self.price = Decimal(str(price))
            self.sku = sku
            self.available_stock = 10

        def is_in_stock(self, qty):
            return qty <= self.available_stock

        def reserve_stock(self, qty, tag=None):
            # do not modify available_stock to simulate repo responsibility
            return True

    class DummyCustomer:
        def __init__(self, id):
            self.id = id

    class DummyOrderRepo:
        def add(self, order):
            # Return order; repository would normally persist and assign id
            return order

    class DummyCustomerRepo:
        def get_by_id(self, cid):
            return DummyCustomer(cid)

    class DummyProductRepo:
        def get_by_id(self, pid):
            return DummyProduct(pid, "Prod", "9.99")

    order_repo = DummyOrderRepo()
    customer_repo = DummyCustomerRepo()
    product_repo = DummyProductRepo()

    svc = OrderService(order_repo, customer_repo, product_repo)

    order_data = {
        "customer_id": 1,
        "items": [{"product_id": 1, "quantity": 2}],
        "shipping_address": "123 Main St",
    }

    order = svc.create_order(order_data)

    # Expectation: order should have an `id` assigned by service/repo
    assert getattr(order, "id", None) is not None

    # Total should equal unit_price * quantity (9.99 * 2)
    assert float(order.total_amount) == pytest.approx(19.98, rel=1e-6)
