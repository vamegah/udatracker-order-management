from udatracker.domain.models.product import Product


def test_product_init():
    p = Product(id=1, name='A', price=9.99)
    assert p.name == 'A'
    assert p.price == 9.99
