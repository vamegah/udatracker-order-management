from udatracker.application.services.product_service import ProductService


def test_product_service_list():
    svc = ProductService()
    assert svc.list_products() == []
