from udatracker.domain.models.customer import Customer


def test_customer_init():
    c = Customer(id=1, name='Jane', email='jane@example.com')
    assert c.email == 'jane@example.com'
