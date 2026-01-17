from udatracker.application.services.order_service import OrderService


def test_order_service_list():
    svc = OrderService()
    assert svc.list_orders() == []
