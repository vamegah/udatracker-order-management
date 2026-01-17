from udatracker.infrastructure.repositories.order_repository import OrderRepository


def test_order_repo_list():
    repo = OrderRepository()
    assert repo.list() == []
