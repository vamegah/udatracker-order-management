"""Mappers between domain models and database models."""

from decimal import Decimal
from datetime import datetime

from udatracker.domain.models.customer import Customer as DomainCustomer
from udatracker.domain.models.product import (
    Product as DomainProduct,
    ProductCategory as DomainProductCategory,
)
from udatracker.domain.models.order import (
    Order as DomainOrder,
    OrderItem as DomainOrderItem,
)
from udatracker.core.database_models import (
    Customer as DBCustomer,
    Product as DBProduct,
    Order as DBOrder,
    OrderItem as DBOrderItem,
    ProductCategory as DBProductCategory,
)


class CustomerMapper:
    """Mapper for Customer domain/database models."""

    @staticmethod
    def to_domain(db_customer: DBCustomer) -> DomainCustomer:
        """Convert database customer to domain customer."""
        if not db_customer:
            return None

        # Convert shipping addresses from JSON or related table
        shipping_addresses = []
        # Note: In a real implementation, shipping addresses would be in a separate table

        return DomainCustomer(
            id=db_customer.id,
            name=db_customer.name,
            email=db_customer.email,
            phone=db_customer.phone,
            is_active=db_customer.is_active,
            loyalty_points=db_customer.loyalty_points,
            email_verified=db_customer.email_verified,
            email_verified_at=db_customer.email_verified_at,
            deactivated_at=db_customer.deactivated_at,
            shipping_addresses=shipping_addresses,
        )

    @staticmethod
    def to_database(domain_customer: DomainCustomer) -> DBCustomer:
        """Convert domain customer to database customer."""
        if not domain_customer:
            return None

        return DBCustomer(
            id=domain_customer.id,
            name=domain_customer.name,
            email=domain_customer.email,
            phone=domain_customer.phone,
            is_active=domain_customer.is_active,
            loyalty_points=domain_customer.loyalty_points,
            email_verified=domain_customer.email_verified,
            email_verified_at=domain_customer.email_verified_at,
            deactivated_at=domain_customer.deactivated_at,
        )


class ProductMapper:
    """Mapper for Product domain/database models."""

    @staticmethod
    def to_domain(db_product: DBProduct) -> DomainProduct:
        """Convert database product to domain product."""
        if not db_product:
            return None

        # Map database enum to domain enum
        category_map = {
            DBProductCategory.ELECTRONICS: DomainProductCategory.ELECTRONICS,
            DBProductCategory.CLOTHING: DomainProductCategory.CLOTHING,
            DBProductCategory.BOOKS: DomainProductCategory.BOOKS,
            DBProductCategory.HOME: DomainProductCategory.HOME,
            DBProductCategory.SPORTS: DomainProductCategory.SPORTS,
            DBProductCategory.OTHER: DomainProductCategory.OTHER,
        }

        category = category_map.get(db_product.category, DomainProductCategory.OTHER)

        return DomainProduct(
            id=db_product.id,
            name=db_product.name,
            description=db_product.description or "",
            price=Decimal(str(db_product.price)),
            stock_quantity=db_product.stock_quantity,
            sku=db_product.sku,
            category=category,
            weight_kg=db_product.weight_kg,
            dimensions=db_product.dimensions,
            is_active=db_product.is_active,
            low_stock_threshold=db_product.low_stock_threshold or 10,
            deactivated_at=db_product.deactivated_at,
        )

    @staticmethod
    def to_database(domain_product: DomainProduct) -> DBProduct:
        """Convert domain product to database product."""
        if not domain_product:
            return None

        # Map domain enum to database enum
        category_map = {
            DomainProductCategory.ELECTRONICS: DBProductCategory.ELECTRONICS,
            DomainProductCategory.CLOTHING: DBProductCategory.CLOTHING,
            DomainProductCategory.BOOKS: DBProductCategory.BOOKS,
            DomainProductCategory.HOME: DBProductCategory.HOME,
            DomainProductCategory.SPORTS: DBProductCategory.SPORTS,
            DomainProductCategory.OTHER: DBProductCategory.OTHER,
        }

        category = category_map.get(domain_product.category, DBProductCategory.OTHER)

        return DBProduct(
            id=domain_product.id,
            name=domain_product.name,
            description=domain_product.description,
            price=float(domain_product.price),
            stock_quantity=domain_product.stock_quantity,
            available_stock=domain_product.available_stock,
            reserved_stock=domain_product.reserved_stock,
            sku=domain_product.sku,
            category=category,
            weight_kg=domain_product.weight_kg,
            dimensions=domain_product.dimensions,
            is_active=domain_product.is_active,
            low_stock_threshold=domain_product.low_stock_threshold,
            deactivated_at=domain_product.deactivated_at,
        )


class OrderMapper:
    """Mapper for Order domain/database models."""

    @staticmethod
    def to_domain(db_order: DBOrder, db_customer: DBCustomer = None) -> DomainOrder:
        """Convert database order to domain order."""
        if not db_order:
            return None

        # Get customer
        customer = None
        if db_customer:
            customer = CustomerMapper.to_domain(db_customer)
        elif db_order.customer:
            customer = CustomerMapper.to_domain(db_order.customer)

        if not customer:
            raise ValueError("Customer not found for order")

        # Convert order items
        items = []
        for db_item in db_order.items:
            item = OrderItemMapper.to_domain(db_item)
            if item:
                items.append(item)

        return DomainOrder(
            id=db_order.id,
            customer=customer,
            items=items,
            shipping_address=db_order.shipping_address,
            status=db_order.status,
            discount_code=db_order.discount_code,
            tracking_number=db_order.tracking_number,
            cancellation_reason=db_order.cancellation_reason,
            delivery_date=db_order.delivery_date,
        )

    @staticmethod
    def to_database(domain_order: DomainOrder) -> DBOrder:
        """Convert domain order to database order."""
        if not domain_order:
            return None

        db_order = DBOrder(
            id=domain_order.id,
            customer_id=domain_order.customer.id,
            status=domain_order.status,
            total_amount=float(domain_order.total_amount),
            discount_amount=float(domain_order.discount_amount),
            discount_code=domain_order.discount_code,
            shipping_address=domain_order.shipping_address,
            tracking_number=domain_order.tracking_number,
            cancellation_reason=domain_order.cancellation_reason,
            order_date=domain_order.order_date,
            delivery_date=domain_order.delivery_date,
        )

        return db_order


class OrderItemMapper:
    """Mapper for OrderItem domain/database models."""

    @staticmethod
    def to_domain(db_item: DBOrderItem) -> DomainOrderItem:
        """Convert database order item to domain order item."""
        if not db_item:
            return None

        return DomainOrderItem(
            product_id=db_item.product_id,
            product_name=db_item.product_name,
            quantity=db_item.quantity,
            unit_price=Decimal(str(db_item.unit_price)),
            sku=db_item.sku,
        )

    @staticmethod
    def to_database(domain_item: DomainOrderItem, order_id: int) -> DBOrderItem:
        """Convert domain order item to database order item."""
        if not domain_item:
            return None

        return DBOrderItem(
            order_id=order_id,
            product_id=domain_item.product_id,
            product_name=domain_item.product_name,
            quantity=domain_item.quantity,
            unit_price=float(domain_item.unit_price),
            sku=domain_item.sku,
        )
