from udatracker.infrastructure.repositories.customer_repository import CustomerRepository


def test_customer_repo_list():
    repo = CustomerRepository()
    assert repo.list() == []
