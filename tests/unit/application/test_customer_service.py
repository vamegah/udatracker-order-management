from udatracker.application.services.customer_service import CustomerService


def test_customer_service_list():
    svc = CustomerService()
    assert svc.list_customers() == []
