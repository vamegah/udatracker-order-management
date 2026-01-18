"""Metrics and monitoring middleware."""

from flask import request, Response
import time
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import logging

logger = logging.getLogger(__name__)

# Define metrics
REQUEST_COUNT = Counter(
    "udatracker_requests_total",
    "Total number of requests",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "udatracker_request_latency_seconds",
    "Request latency in seconds",
    ["method", "endpoint"],
)

ORDER_CREATED = Counter(
    "udatracker_orders_created_total", "Total number of orders created"
)

ORDER_STATUS_CHANGED = Counter(
    "udatracker_orders_status_changed_total",
    "Total number of order status changes",
    ["from_status", "to_status"],
)

PRODUCT_SOLD = Counter(
    "udatracker_products_sold_total",
    "Total number of products sold",
    ["product_id", "product_name"],
)

CUSTOMER_REGISTERED = Counter(
    "udatracker_customers_registered_total", "Total number of customers registered"
)


def setup_metrics(app):
    """Set up metrics middleware for the Flask app."""

    @app.before_request
    def before_request():
        request.start_time = time.time()

    @app.after_request
    def after_request(response):
        if hasattr(request, "start_time"):
            latency = time.time() - request.start_time

            # Record metrics
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.endpoint or request.path,
                status=response.status_code,
            ).inc()

            REQUEST_LATENCY.labels(
                method=request.method, endpoint=request.endpoint or request.path
            ).observe(latency)

            # Log slow requests
            if latency > 1.0:  # More than 1 second
                logger.warning(
                    f"Slow request: {request.method} {request.path} "
                    f"took {latency:.2f}s"
                )

        return response

    @app.route("/metrics")
    def metrics():
        """Prometheus metrics endpoint."""
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    @app.route("/health/detailed")
    def detailed_health():
        """Detailed health check with metrics."""
        from udatracker.core.database import db

        health_status = {"status": "healthy", "timestamp": time.time(), "checks": {}}

        # Database health check
        try:
            db.session.execute("SELECT 1")
            health_status["checks"]["database"] = "healthy"
        except Exception as e:
            health_status["checks"]["database"] = "unhealthy"
            health_status["status"] = "degraded"
            health_status["database_error"] = str(e)

        # Metrics health check
        try:
            generate_latest()
            health_status["checks"]["metrics"] = "healthy"
        except Exception as e:
            health_status["checks"]["metrics"] = "unhealthy"
            health_status["status"] = "degraded"

        return health_status


def record_order_created(order):
    """Record metrics when an order is created."""
    ORDER_CREATED.inc()

    for item in order.items:
        PRODUCT_SOLD.labels(
            product_id=str(item.product_id), product_name=item.product_name
        ).inc(item.quantity)


def record_order_status_change(from_status, to_status):
    """Record metrics when order status changes."""
    ORDER_STATUS_CHANGED.labels(from_status=from_status, to_status=to_status).inc()


def record_customer_registered(customer):
    """Record metrics when a customer registers."""
    CUSTOMER_REGISTERED.inc()
