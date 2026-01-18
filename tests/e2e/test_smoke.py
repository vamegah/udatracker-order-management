"""Smoke tests for production deployment."""

import pytest
import requests
import time
import json


class TestProductionSmoke:
    """Smoke tests to run against production/staging."""

    @pytest.fixture
    def base_url(self):
        """Get base URL from environment or use default."""
        import os

        return os.getenv("UDATRACKER_URL", "http://localhost:5000")

    def test_health_endpoint(self, base_url):
        """Test health endpoint responds."""
        url = f"{base_url}/health"

        # Retry for up to 30 seconds
        for i in range(30):
            try:
                response = requests.get(url, timeout=5)
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "healthy"
                print(f"Health check passed after {i+1} attempts")
                return
            except (requests.RequestException, AssertionError) as e:
                if i == 29:  # Last attempt
                    raise
                time.sleep(1)

    def test_api_root(self, base_url):
        """Test API root responds."""
        url = f"{base_url}/"
        response = requests.get(url, timeout=10)
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert data["service"] == "Udatracker Order Management System"

    def test_create_and_retrieve_order(self, base_url):
        """Test basic order creation workflow."""
        # Create customer
        customer_data = {
            "name": "Smoke Test Customer",
            "email": f"smoke.test.{int(time.time())}@example.com",
            "phone": "+1-555-000-0000",
        }

        response = requests.post(
            f"{base_url}/api/customers", json=customer_data, timeout=10
        )
        assert response.status_code == 201
        customer = response.json()

        # Create product
        product_data = {
            "name": "Smoke Test Product",
            "price": "99.99",
            "stock_quantity": 100,
        }

        response = requests.post(
            f"{base_url}/api/products", json=product_data, timeout=10
        )
        assert response.status_code == 201
        product = response.json()

        # Create order
        order_data = {
            "customer_id": customer["id"],
            "items": [
                {
                    "product_id": product["id"],
                    "quantity": 1,
                    "unit_price": product["price"],
                }
            ],
            "shipping_address": "123 Smoke Test St, Test City, TC 12345",
        }

        response = requests.post(f"{base_url}/api/orders", json=order_data, timeout=10)
        assert response.status_code == 201
        order = response.json()

        # Verify order can be retrieved
        response = requests.get(f"{base_url}/api/orders/{order['id']}", timeout=10)
        assert response.status_code == 200
        retrieved_order = response.json()
        assert retrieved_order["id"] == order["id"]
        assert retrieved_order["customer_id"] == customer["id"]

        # Clean up (optional)
        # In production, we might not want to delete test data
        print(
            f"Smoke test created: Customer {customer['id']}, Product {product['id']}, Order {order['id']}"
        )

    def test_error_handling(self, base_url):
        """Test error responses are proper."""
        # Test 404
        response = requests.get(f"{base_url}/api/nonexistent", timeout=5)
        assert response.status_code == 404

        # Test invalid JSON
        response = requests.post(
            f"{base_url}/api/orders",
            data="invalid json",
            headers={"Content-Type": "application/json"},
            timeout=5,
        )
        assert response.status_code == 400

    def test_metrics_endpoint(self, base_url):
        """Test metrics endpoint if enabled."""
        response = requests.get(f"{base_url}/metrics", timeout=5)
        # Metrics endpoint might return 200 or 404 if disabled
        if response.status_code == 200:
            # Should contain Prometheus metrics format
            assert "udatracker_requests_total" in response.text

    def test_concurrent_requests(self, base_url):
        """Test handling of concurrent requests."""
        import concurrent.futures

        def make_request(i):
            try:
                response = requests.get(f"{base_url}/health", timeout=5)
                return response.status_code
            except Exception as e:
                return str(e)

        # Make 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request, i) for i in range(10)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        # All should succeed (200) or timeout gracefully
        success_count = sum(1 for r in results if r == 200)
        print(f"Concurrent requests: {success_count}/10 succeeded")
        assert success_count >= 8  # Allow some failures in smoke test


@pytest.mark.slow
class TestPerformanceSmoke:
    """Performance smoke tests."""

    @pytest.fixture
    def base_url(self):
        import os

        return os.getenv("UDATRACKER_URL", "http://localhost:5000")

    def test_response_times(self, base_url):
        """Test that response times are within acceptable limits."""
        endpoints = ["/health", "/api/products", "/api/customers", "/api/orders"]

        max_response_time = 2.0  # seconds

        for endpoint in endpoints:
            start_time = time.time()
            response = requests.get(f"{base_url}{endpoint}", timeout=10)
            elapsed = time.time() - start_time

            assert (
                response.status_code == 200
            ), f"{endpoint} returned {response.status_code}"
            assert (
                elapsed < max_response_time
            ), f"{endpoint} took {elapsed:.2f}s (max: {max_response_time}s)"

            print(f"{endpoint}: {elapsed:.3f}s")

    def test_database_connection_pool(self, base_url):
        """Test database connection handling."""
        # Make rapid sequential requests to test connection pooling
        start_time = time.time()

        for i in range(20):
            response = requests.get(f"{base_url}/health", timeout=5)
            assert response.status_code == 200

        total_time = time.time() - start_time
        avg_time = total_time / 20

        print(f"20 sequential requests: total={total_time:.2f}s, avg={avg_time:.3f}s")
        assert avg_time < 0.5  # Should be much faster with connection pooling
