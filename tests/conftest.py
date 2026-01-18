# import pytest
# from typing import Generator, Dict, Any
# from unittest.mock import Mock, patch
# import sys
# import os

# # Add src to path
# sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

# from udatracker.core.config import TestingConfig
# from udatracker.api.app import create_app
# from udatracker.core.database import db


# @pytest.fixture(scope="session")
# def app():
#     """Create a Flask app configured for testing."""
#     app = create_app(config_class=TestingConfig)

#     with app.app_context():
#         db.create_all()
#         yield app
#         db.drop_all()


# @pytest.fixture
# def client(app):
#     """Create a test client."""
#     return app.test_client()


# @pytest.fixture
# def runner(app):
#     """Create a CLI runner."""
#     return app.test_cli_runner()


# @pytest.fixture(scope="function")
# def session(app):
#     """Create a new database session for a test."""
#     with app.app_context():
#         connection = db.engine.connect()
#         transaction = connection.begin()
#         options = dict(bind=connection, binds={})
#         session = db.create_scoped_session(options=options)

#         db.session = session

#         yield session

#         transaction.rollback()
#         connection.close()
#         session.remove()


# @pytest.fixture
# def mock_repository():
#     """Mock repository fixture."""
#     return Mock()


# @pytest.fixture
# def sample_order_data() -> Dict[str, Any]:
#     """Sample order data for tests."""
#     return {
#         "customer_id": 1,
#         "items": [
#             {"product_id": 1, "quantity": 2, "price": 25.99},
#             {"product_id": 2, "quantity": 1, "price": 15.50},
#         ],
#         "shipping_address": "123 Main St, Anytown, USA",
#         "status": "pending",
#     }


# @pytest.fixture
# def sample_product_data() -> Dict[str, Any]:
#     """Sample product data for tests."""
#     return {
#         "name": "Test Product",
#         "description": "A test product description",
#         "price": 29.99,
#         "stock_quantity": 100,
#         "sku": "TEST-001",
#     }
