"""SQLAlchemy models for the database."""

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Boolean,
    Text,
    ForeignKey,
    Numeric,
    Enum,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

db = SQLAlchemy()


class ProductCategory(enum.Enum):
    """Product categories enum for database."""

    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    BOOKS = "books"
    HOME = "home"
    SPORTS = "sports"
    OTHER = "other"


class Customer(db.Model):
    """Customer database model."""

    __tablename__ = "customers"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20))
    is_active = Column(Boolean, default=True)
    loyalty_points = Column(Integer, default=0)
    email_verified = Column(Boolean, default=False)
    email_verified_at = Column(DateTime)
    deactivated_at = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationship
    orders = relationship(
        "Order", back_populates="customer", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Customer {self.name} ({self.email})>"


class Product(db.Model):
    """Product database model."""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    price = Column(Numeric(10, 2), nullable=False)
    stock_quantity = Column(Integer, default=0)
    available_stock = Column(Integer, default=0)
    reserved_stock = Column(Integer, default=0)
    sku = Column(String(50), unique=True, index=True)
    category = Column(Enum(ProductCategory), default=ProductCategory.OTHER)
    weight_kg = Column(Float)
    dimensions = Column(String(50))
    is_active = Column(Boolean, default=True)
    low_stock_threshold = Column(Integer, default=10)
    deactivated_at = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Product {self.name} (${self.price})>"


class Order(db.Model):
    """Order database model."""

    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    status = Column(String(20), default="pending", index=True)
    total_amount = Column(Numeric(10, 2), default=0)
    discount_amount = Column(Numeric(10, 2), default=0)
    discount_code = Column(String(50))
    shipping_address = Column(Text, nullable=False)
    tracking_number = Column(String(100))
    cancellation_reason = Column(Text)
    order_date = Column(DateTime, default=func.now())
    delivery_date = Column(DateTime)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    customer = relationship("Customer", back_populates="orders")
    items = relationship(
        "OrderItem", back_populates="order", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Order {self.id} ({self.status})>"


class OrderItem(db.Model):
    """Order item database model."""

    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product_name = Column(String(200), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    sku = Column(String(50))
    created_at = Column(DateTime, default=func.now())

    # Relationships
    order = relationship("Order", back_populates="items")
    product = relationship("Product")

    def __repr__(self):
        return f"<OrderItem {self.product_name} x{self.quantity}>"
