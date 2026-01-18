"""Product API routes."""

from flask import Blueprint, request, jsonify
from decimal import Decimal

from udatracker.application.services.product_service import ProductService
from udatracker.infrastructure.repositories.product_repository import ProductRepository
from udatracker.domain.models.product import ProductCategory
from udatracker.core.database import db

products_bp = Blueprint("products", __name__)


def get_product_service():
    """Get ProductService instance."""
    product_repo = ProductRepository(db.session)
    return ProductService(product_repo)


@products_bp.route("/products", methods=["POST"])
def create_product():
    """Create a new product."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        service = get_product_service()
        product = service.create_product(data)

        return jsonify(product.to_dict()), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    """Get product by ID."""
    try:
        service = get_product_service()
        product = service.get_product(product_id)

        return jsonify(product.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 404


@products_bp.route("/products", methods=["GET"])
def get_products():
    """Get products with optional filters."""
    try:
        service = get_product_service()

        # Filter by category
        category = request.args.get("category")
        if category:
            products = service.get_products_by_category(category)

        # Filter by price range
        elif request.args.get("min_price") and request.args.get("max_price"):
            min_price = Decimal(request.args.get("min_price"))
            max_price = Decimal(request.args.get("max_price"))
            products = service.get_products_by_price_range(min_price, max_price)

        # Search by name
        elif request.args.get("search"):
            search_term = request.args.get("search")
            products = service.search_products(search_term)

        # Get in-stock products
        elif request.args.get("in_stock") == "true":
            products = service.get_in_stock_products()

        # Get low-stock products
        elif request.args.get("low_stock") == "true":
            products = service.get_low_stock_products()

        # Get all products
        else:
            products = service.get_all_products()

        return jsonify([product.to_dict() for product in products])

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@products_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    """Update product."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        service = get_product_service()
        product = service.update_product(product_id, data)

        return jsonify(product.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@products_bp.route("/products/<int:product_id>/stock", methods=["PATCH"])
def update_stock(product_id):
    """Update product stock."""
    try:
        data = request.get_json()
        if not data or "quantity" not in data:
            return jsonify({"error": "Quantity is required"}), 400

        service = get_product_service()
        product = service.update_stock(product_id, data["quantity"])

        return jsonify(product.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@products_bp.route("/products/<int:product_id>/price", methods=["PATCH"])
def update_price(product_id):
    """Update product price."""
    try:
        data = request.get_json()
        if not data or "price" not in data:
            return jsonify({"error": "Price is required"}), 400

        new_price = Decimal(str(data["price"]))
        service = get_product_service()
        product = service.update_price(product_id, new_price)

        return jsonify(product.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@products_bp.route("/products/<int:product_id>/activate", methods=["POST"])
def activate_product(product_id):
    """Activate product."""
    try:
        service = get_product_service()
        product = service.activate_product(product_id)

        return jsonify(product.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@products_bp.route("/products/<int:product_id>/deactivate", methods=["POST"])
def deactivate_product(product_id):
    """Deactivate product."""
    try:
        service = get_product_service()
        product = service.deactivate_product(product_id)

        return jsonify(product.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@products_bp.route("/products/statistics", methods=["GET"])
def get_product_statistics():
    """Get product statistics."""
    try:
        service = get_product_service()
        stats = service.get_statistics()

        return jsonify(stats)

    except Exception as e:
        return jsonify({"error": str(e)}), 400
