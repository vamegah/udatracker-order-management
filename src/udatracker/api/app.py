"""Flask application factory."""

from datetime import datetime
from flask import Flask, jsonify
from flask_cors import CORS
import logging

from udatracker.core.config import Config
from udatracker.core.database import db
from udatracker.api.routes.orders import orders_bp
from udatracker.api.routes.products import products_bp
from udatracker.api.routes.customers import customers_bp
from udatracker.api.middleware.error_handlers import register_error_handlers
from udatracker.api.middleware.metrics import setup_metrics


def create_app(config_class=Config):
    """Create and configure Flask application."""
    app = Flask(__name__)

    # Load configuration
    app.config.from_object(config_class.get_config())

    # Initialize extensions
    db.init_app(app)
    CORS(app)

    # Setup logging
    setup_logging(app)

    # Register error handlers
    register_error_handlers(app)

    # Setup metrics
    if app.config.get("ENABLE_METRICS", True):
        setup_metrics(app)

    # Import models to ensure they're registered with SQLAlchemy
    with app.app_context():
        from udatracker.core import database_models  # noqa: F401

        if app.config.get("CREATE_TABLES", True):
            db.create_all()

    # Register blueprints
    app.register_blueprint(orders_bp, url_prefix="/api")
    app.register_blueprint(products_bp, url_prefix="/api")
    app.register_blueprint(customers_bp, url_prefix="/api")

    # Health check endpoint
    @app.route("/health")
    def health_check():
        return jsonify(
            {
                "status": "healthy",
                "service": "udatracker",
                "version": "1.0.0",
                "timestamp": datetime.utcnow().isoformat(),
            }
        )

    # Root endpoint
    @app.route("/")
    def index():
        return jsonify(
            {
                "service": "Udatracker Order Management System",
                "version": "1.0.0",
                "endpoints": {
                    "api": "/api",
                    "health": "/health",
                    "metrics": "/metrics" if app.config.get("ENABLE_METRICS") else None,
                    "docs": "/api-docs",
                },
            }
        )

    return app


def setup_logging(app):
    """Setup application logging."""
    if not app.debug:
        # Production logging
        import logging.handlers

        # Create logs directory if it doesn't exist
        import os

        os.makedirs("logs", exist_ok=True)

        # File handler
        file_handler = logging.handlers.RotatingFileHandler(
            "logs/udatracker.log", maxBytes=10485760, backupCount=10  # 10MB
        )
        file_handler.setLevel(logging.INFO)
        file_formatter = logging.Formatter(
            "%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]"
        )
        file_handler.setFormatter(file_formatter)
        app.logger.addHandler(file_handler)

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter("%(levelname)s: %(message)s")
        console_handler.setFormatter(console_formatter)
        app.logger.addHandler(console_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info("Udatracker startup")
    else:
        # Development logging
        app.logger.setLevel(logging.DEBUG)
