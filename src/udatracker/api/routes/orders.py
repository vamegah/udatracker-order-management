"""Order API routes."""

from flask import Blueprint, request, jsonify
from decimal import Decimal
from datetime import datetime

from udatracker.application.services.order_service import OrderService
from udatracker.infrastructure.repositories.order_repository import OrderRepository
from udatracker.infrastructure.repositories.customer_repository import (
    CustomerRepository,
)
from udatracker.infrastructure.repositories.product_repository import ProductRepository
from udatracker.core.database import db

orders_bp = Blueprint("orders", __name__)


def get_order_service():
    """Get OrderService instance with dependencies."""
    order_repo = OrderRepository(db.session)
    customer_repo = CustomerRepository(db.session)
    product_repo = ProductRepository(db.session)
    return OrderService(order_repo, customer_repo, product_repo)


@orders_bp.route("/orders", methods=["POST"])
def create_order():
    """Create a new order."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        # Validate required fields
        required_fields = ["customer_id", "items", "shipping_address"]
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400

        service = get_order_service()
        order = service.create_order(data)

        return jsonify(order.to_dict()), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    """Get order by ID."""
    try:
        service = get_order_service()
        order = service.get_order(order_id)
        return jsonify(order.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 404


@orders_bp.route("/orders", methods=["GET"])
def get_orders():
    """Get orders with optional filters."""
    try:
        service = get_order_service()

        # Filter by status
        status = request.args.get("status")
        if status:
            orders = service.get_orders_by_status(status)

        # Filter by customer
        elif request.args.get("customer_id"):
            customer_id = int(request.args.get("customer_id"))
            orders = service.get_customer_orders(customer_id)

        # Filter by date range
        elif request.args.get("start_date") and request.args.get("end_date"):
            start_date = datetime.fromisoformat(request.args.get("start_date"))
            end_date = datetime.fromisoformat(request.args.get("end_date"))
            orders = service.get_orders_by_date_range(start_date, end_date)

        # Get recent orders
        else:
            limit = request.args.get("limit", 10, type=int)
            orders = service.get_recent_orders(limit)

        return jsonify([order.to_dict() for order in orders])

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>/status", methods=["PATCH"])
def update_order_status(order_id):
    """Update order status."""
    try:
        data = request.get_json()
        if not data or "status" not in data:
            return jsonify({"error": "Status is required"}), 400

        service = get_order_service()
        order = service.update_order_status(order_id, data["status"])

        return jsonify(order.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>/cancel", methods=["POST"])
def cancel_order(order_id):
    """Cancel an order."""
    try:
        data = request.get_json()
        reason = data.get("reason") if data else None

        service = get_order_service()
        order = service.cancel_order(order_id, reason)

        return jsonify(order.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>/ship", methods=["POST"])
def ship_order(order_id):
    """Ship an order."""
    try:
        data = request.get_json()
        if not data or "tracking_number" not in data:
            return jsonify({"error": "Tracking number is required"}), 400

        service = get_order_service()
        order = service.ship_order(order_id, data["tracking_number"])

        return jsonify(order.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>/deliver", methods=["POST"])
def deliver_order(order_id):
    """Mark order as delivered."""
    try:
        service = get_order_service()
        order = service.deliver_order(order_id)

        return jsonify(order.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>/items", methods=["POST"])
def add_order_item(order_id):
    """Add item to order."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        service = get_order_service()
        order = service.add_item_to_order(order_id, data)

        return jsonify(order.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>/items/<sku>", methods=["DELETE"])
def remove_order_item(order_id, sku):
    """Remove item from order."""
    try:
        service = get_order_service()
        order = service.remove_item_from_order(order_id, sku)

        return jsonify(order.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>/discount", methods=["POST"])
def apply_discount(order_id):
    """Apply discount to order."""
    try:
        data = request.get_json()
        if not data or "discount_amount" not in data:
            return jsonify({"error": "Discount amount is required"}), 400

        discount_amount = Decimal(str(data["discount_amount"]))

        service = get_order_service()
        order = service.apply_discount(order_id, discount_amount)

        return jsonify(order.to_dict())

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/statistics", methods=["GET"])
def get_order_statistics():
    """Get order statistics."""
    try:
        service = get_order_service()
        stats = service.get_statistics()

        return jsonify(stats)

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@orders_bp.route("/orders/<int:order_id>/total", methods=["GET"])
def get_order_total(order_id):
    """Calculate order total with tax."""
    try:
        tax_rate = request.args.get("tax_rate", 0.0825, type=float)

        service = get_order_service()
        total, tax = service.calculate_order_total_with_tax(
            order_id, Decimal(str(tax_rate))
        )

        return jsonify(
            {
                "order_id": order_id,
                "subtotal": str(total - tax),
                "tax": str(tax),
                "total": str(total),
            }
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 400
