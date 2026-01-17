from udatracker.infrastructure.repositories.product_repository import ProductRepository


def test_product_repo_list():
    repo = ProductRepository()
    assert repo.list() == []
