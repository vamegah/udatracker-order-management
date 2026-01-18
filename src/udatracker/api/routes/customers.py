"""Customer API routes."""

from flask import Blueprint, request, jsonify
from datetime import datetime

from udatracker.application.services.customer_service import CustomerService
from udatracker.infrastructure.repositories.customer_repository import (
    CustomerRepository,
)
from udatracker.core.database import db

customers_bp = Blueprint("customers", __name__)


def get_customer_service():
    """Get CustomerService instance."""
    customer_repo = CustomerRepository(db.session)
    return CustomerService(customer_repo)


@customers_bp.route("/customers", methods=["POST"])
def create_customer():
    """Create a new customer."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        service = get_customer_service()
        customer = service.create_customer(data)

        return jsonify(customer.to_dict()), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/<int:customer_id>", methods=["GET"])
def get_customer(customer_id):
    """Get customer by ID."""
    try:
        service = get_customer_service()
        customer = service.get_customer(customer_id)

        return jsonify(customer.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 404


@customers_bp.route("/customers", methods=["GET"])
def get_customers():
    """Get customers with optional filters."""
    try:
        service = get_customer_service()

        # Search by name
        search = request.args.get("search")
        if search:
            customers = service.search_customers(search)

        # Get active customers
        elif request.args.get("active") == "true":
            customers = service.get_active_customers()

        # Get top customers by loyalty
        elif request.args.get("top_loyalty"):
            limit = int(request.args.get("top_loyalty", 10))
            customers = service.get_top_customers_by_loyalty(limit)

        # Get all customers
        else:
            customers = service.get_all_customers()

        return jsonify([customer.to_dict() for customer in customers])

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/<int:customer_id>", methods=["PUT"])
def update_customer(customer_id):
    """Update customer."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        service = get_customer_service()
        customer = service.update_customer(customer_id, data)

        return jsonify(customer.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/<int:customer_id>/email", methods=["PATCH"])
def update_customer_email(customer_id):
    """Update customer email."""
    try:
        data = request.get_json()
        if not data or "email" not in data:
            return jsonify({"error": "Email is required"}), 400

        service = get_customer_service()
        customer = service.update_email(customer_id, data["email"])

        return jsonify(customer.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/<int:customer_id>/loyalty", methods=["PATCH"])
def update_loyalty_points(customer_id):
    """Update customer loyalty points."""
    try:
        data = request.get_json()
        if not data or "points" not in data:
            return jsonify({"error": "Points are required"}), 400

        service = get_customer_service()
        customer = service.update_loyalty_points(customer_id, data["points"])

        return jsonify(customer.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/<int:customer_id>/addresses", methods=["POST"])
def add_shipping_address(customer_id):
    """Add shipping address to customer."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        required_fields = ["street", "city", "state", "zip_code", "country"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400

        service = get_customer_service()
        customer = service.add_shipping_address(customer_id, data)

        return jsonify(customer.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/<int:customer_id>/activate", methods=["POST"])
def activate_customer(customer_id):
    """Activate customer account."""
    try:
        service = get_customer_service()
        customer = service.activate_customer(customer_id)

        return jsonify(customer.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/<int:customer_id>/deactivate", methods=["POST"])
def deactivate_customer(customer_id):
    """Deactivate customer account."""
    try:
        service = get_customer_service()
        customer = service.deactivate_customer(customer_id)

        return jsonify(customer.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/<int:customer_id>/verify-email", methods=["POST"])
def verify_customer_email(customer_id):
    """Verify customer email."""
    try:
        service = get_customer_service()
        customer = service.verify_email(customer_id)

        return jsonify(customer.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@customers_bp.route("/customers/statistics", methods=["GET"])
def get_customer_statistics():
    """Get customer statistics."""
    try:
        service = get_customer_service()
        stats = service.get_statistics()

        return jsonify(stats)

    except Exception as e:
        return jsonify({"error": str(e)}), 400
