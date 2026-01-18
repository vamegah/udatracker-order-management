"""Load testing with Locust."""

import random
from locust import HttpUser, task, between, tag
from faker import Faker

fake = Faker()


class UdatrackerUser(HttpUser):
    """Simulate user interactions with Udatracker."""

    wait_time = between(1, 3)

    def on_start(self):
        """Called when a simulated user starts."""
        self.customer_id = None
        self.product_ids = []

        # Get some product IDs to work with
        response = self.client.get("/api/products")
        if response.status_code == 200:
            products = response.json()
            self.product_ids = [p["id"] for p in products[:5]]

    @tag("browse")
    @task(3)
    def browse_products(self):
        """Browse products."""
        self.client.get("/api/products")
        if self.product_ids:
            product_id = random.choice(self.product_ids)
            self.client.get(f"/api/products/{product_id}")

    @tag("customer")
    @task(1)
    def create_customer(self):
        """Create a new customer."""
        customer_data = {
            "name": fake.name(),
            "email": fake.email(),
            "phone": fake.phone_number(),
        }
        response = self.client.post("/api/customers", json=customer_data)
        if response.status_code == 201:
            self.customer_id = response.json()["id"]

    @tag("order")
    @task(2)
    def create_order(self):
        """Create an order."""
        if not self.customer_id or not self.product_ids:
            return

        # Create order with 1-3 random products
        num_items = random.randint(1, 3)
        items = []

        for _ in range(num_items):
            product_id = random.choice(self.product_ids)
            items.append(
                {
                    "product_id": product_id,
                    "quantity": random.randint(1, 3),
                    "unit_price": "99.99",  # Would get from product in real scenario
                }
            )

        order_data = {
            "customer_id": self.customer_id,
            "items": items,
            "shipping_address": fake.address(),
        }

        response = self.client.post("/api/orders", json=order_data)
        if response.status_code == 201:
            order_id = response.json()["id"]

            # Sometimes apply discount
            if random.random() < 0.3:
                discount_data = {"discount_amount": "10.00"}
                self.client.post(f"/api/orders/{order_id}/discount", json=discount_data)

    @tag("status")
    @task(1)
    def check_order_status(self):
        """Check order status."""
        if self.customer_id:
            self.client.get(f"/api/orders?customer_id={self.customer_id}")

    @tag("health")
    @task(5)
    def check_health(self):
        """Check health endpoint."""
        self.client.get("/health")

    @tag("statistics")
    @task(1)
    def view_statistics(self):
        """View statistics."""
        self.client.get("/api/orders/statistics")
        self.client.get("/api/products/statistics")
        self.client.get("/api/customers/statistics")


class AdminUser(HttpUser):
    """Simulate admin user interactions."""

    wait_time = between(2, 5)

    def on_start(self):
        """Admin user setup."""
        # In real scenario, would include authentication
        self.headers = {"X-Admin-Token": "test-token"}

    @task(3)
    def manage_products(self):
        """Admin product management."""
        self.client.get("/api/products", headers=self.headers)

        # Occasionally create a new product
        if random.random() < 0.1:
            product_data = {
                "name": f"Test Product {random.randint(1000, 9999)}",
                "price": str(random.randint(10, 1000)),
                "stock_quantity": random.randint(10, 100),
                "category": random.choice(["electronics", "clothing", "books"]),
            }
            self.client.post("/api/products", json=product_data, headers=self.headers)

    @task(2)
    def manage_customers(self):
        """Admin customer management."""
        self.client.get("/api/customers", headers=self.headers)

    @task(2)
    def view_all_orders(self):
        """View all orders."""
        self.client.get("/api/orders", headers=self.headers)

    @task(1)
    def view_metrics(self):
        """View metrics."""
        self.client.get("/metrics", headers=self.headers)
