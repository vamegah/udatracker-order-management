"""Enhanced error handling middleware."""

import traceback
from flask import jsonify, request
import logging

from udatracker.domain.exceptions import (
    DomainError,
    OrderValidationError,
    OrderStateError,
    InventoryError,
    CustomerValidationError,
    ProductValidationError,
    PriceError,
)
from udatracker.infrastructure.repositories.base_repository import RepositoryError

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    """Register error handlers for the Flask app."""

    @app.errorhandler(OrderValidationError)
    def handle_order_validation_error(error):
        logger.warning(f"Order validation error: {error}")
        return (
            jsonify(
                {
                    "error": "Order validation failed",
                    "message": str(error),
                    "type": "OrderValidationError",
                }
            ),
            400,
        )

    @app.errorhandler(OrderStateError)
    def handle_order_state_error(error):
        logger.warning(f"Order state error: {error}")
        return (
            jsonify(
                {
                    "error": "Invalid order state transition",
                    "message": str(error),
                    "type": "OrderStateError",
                }
            ),
            409,
        )

    @app.errorhandler(InventoryError)
    def handle_inventory_error(error):
        logger.warning(f"Inventory error: {error}")
        return (
            jsonify(
                {
                    "error": "Inventory operation failed",
                    "message": str(error),
                    "type": "InventoryError",
                }
            ),
            400,
        )

    @app.errorhandler(CustomerValidationError)
    def handle_customer_validation_error(error):
        logger.warning(f"Customer validation error: {error}")
        return (
            jsonify(
                {
                    "error": "Customer validation failed",
                    "message": str(error),
                    "type": "CustomerValidationError",
                }
            ),
            400,
        )

    @app.errorhandler(ProductValidationError)
    def handle_product_validation_error(error):
        logger.warning(f"Product validation error: {error}")
        return (
            jsonify(
                {
                    "error": "Product validation failed",
                    "message": str(error),
                    "type": "ProductValidationError",
                }
            ),
            400,
        )

    @app.errorhandler(PriceError)
    def handle_price_error(error):
        logger.warning(f"Price error: {error}")
        return (
            jsonify(
                {
                    "error": "Price validation failed",
                    "message": str(error),
                    "type": "PriceError",
                }
            ),
            400,
        )

    @app.errorhandler(RepositoryError)
    def handle_repository_error(error):
        logger.error(f"Repository error: {error}", exc_info=True)
        return (
            jsonify(
                {
                    "error": "Database operation failed",
                    "message": "An internal database error occurred",
                    "type": "RepositoryError",
                }
            ),
            500,
        )

    @app.errorhandler(DomainError)
    def handle_domain_error(error):
        logger.warning(f"Domain error: {error}")
        return (
            jsonify(
                {
                    "error": "Business rule violation",
                    "message": str(error),
                    "type": "DomainError",
                }
            ),
            400,
        )

    @app.errorhandler(ValueError)
    def handle_value_error(error):
        logger.warning(f"Value error: {error}")
        return (
            jsonify(
                {"error": "Invalid value", "message": str(error), "type": "ValueError"}
            ),
            400,
        )

    @app.errorhandler(KeyError)
    def handle_key_error(error):
        logger.warning(f"Key error: {error}")
        return (
            jsonify(
                {
                    "error": "Missing required field",
                    "message": f"Missing field: {error}",
                    "type": "KeyError",
                }
            ),
            400,
        )

    @app.errorhandler(400)
    def handle_bad_request(error):
        logger.warning(f"Bad request: {error}")
        return (
            jsonify(
                {
                    "error": "Bad request",
                    "message": "The request could not be understood",
                    "type": "BadRequest",
                }
            ),
            400,
        )

    @app.errorhandler(404)
    def handle_not_found(error):
        logger.info(f"Not found: {request.path}")
        return (
            jsonify(
                {
                    "error": "Resource not found",
                    "message": f"The requested resource {request.path} was not found",
                    "type": "NotFound",
                }
            ),
            404,
        )

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        logger.warning(f"Method not allowed: {request.method} {request.path}")
        return (
            jsonify(
                {
                    "error": "Method not allowed",
                    "message": f"The method {request.method} is not allowed for this resource",
                    "type": "MethodNotAllowed",
                }
            ),
            405,
        )

    @app.errorhandler(413)
    def handle_request_entity_too_large(error):
        logger.warning("Request entity too large")
        return (
            jsonify(
                {
                    "error": "Request entity too large",
                    "message": "The request payload is too large",
                    "type": "RequestEntityTooLarge",
                }
            ),
            413,
        )

    @app.errorhandler(422)
    def handle_unprocessable_entity(error):
        logger.warning(f"Unprocessable entity: {error}")
        return (
            jsonify(
                {
                    "error": "Unprocessable entity",
                    "message": "The request was well-formed but contains semantic errors",
                    "type": "UnprocessableEntity",
                }
            ),
            422,
        )

    @app.errorhandler(Exception)
    def handle_generic_error(error):
        error_id = id(error)
        logger.error(f"Unhandled error [{error_id}]: {error}", exc_info=True)

        # In development, include traceback
        if app.debug:
            return (
                jsonify(
                    {
                        "error": "Internal server error",
                        "message": str(error),
                        "traceback": traceback.format_exc(),
                        "error_id": error_id,
                        "type": "InternalServerError",
                    }
                ),
                500,
            )
        else:
            return (
                jsonify(
                    {
                        "error": "Internal server error",
                        "message": "An unexpected error occurred",
                        "error_id": error_id,
                        "type": "InternalServerError",
                    }
                ),
                500,
            )

    # Request logging middleware
    @app.before_request
    def log_request_info():
        logger.info(f"Request: {request.method} {request.path}")
        if (
            request.method in ["POST", "PUT", "PATCH"]
            and request.content_length
            and request.content_length < 1024
        ):
            try:
                logger.debug(f"Request body: {request.get_data(as_text=True)}")
            except:
                pass

    @app.after_request
    def log_response_info(response):
        logger.info(
            f"Response: {request.method} {request.path} - {response.status_code}"
        )
        return response
