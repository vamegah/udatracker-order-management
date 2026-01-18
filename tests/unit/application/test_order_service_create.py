import pytest


def test_create_order_raises_on_empty_products():
    from udatracker.application.services.order_service import OrderService
    from udatracker.domain.exceptions import OrderValidationError

    class DummyRepo:
        def __init__(self, *_):
            pass

        def get_by_id(self, _):
            return object()

    order_repo = DummyRepo()
    customer_repo = DummyRepo()
    product_repo = DummyRepo()

    svc = OrderService(order_repo, customer_repo, product_repo)

    order_data = {"customer_id": 1, "items": [], "shipping_address": "X"}
    with pytest.raises(OrderValidationError):
        svc.create_order(order_data)
