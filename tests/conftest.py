import pytest

@pytest.fixture
def sample_order():
    return {"id": 1, "product_ids": [], "total": 0.0}
