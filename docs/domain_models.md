# Udatracker Domain Models

## Overview
The domain models implement the core business logic for the Udatracker Order Management System following Domain-Driven Design (DDD) principles.

## Models

### 1. Order
The central entity representing customer orders.

**Attributes:**
- `id`: Unique identifier
- `customer`: Customer who placed the order
- `items`: List of OrderItem value objects
- `shipping_address`: Delivery address
- `status`: Current status (pending, confirmed, processing, shipped, delivered, cancelled, returned)
- `total_amount`: Calculated total including discounts
- `order_date`: When order was placed
- `tracking_number`: Shipping tracking number
- `discount_amount`: Applied discount

**Business Rules:**
- Must have at least one item
- Can only be modified in 'pending' state
- Valid status transitions are enforced
- Discounts cannot exceed order total

### 2. OrderItem (Value Object)
Immutable value object representing an item in an order.

**Attributes:**
- `product_id`: Reference to product
- `product_name`: Product name at time of order
- `quantity`: Number of units
- `unit_price`: Price per unit at time of order
- `sku`: Product SKU

**Business Rules:**
- Quantity must be positive
- Unit price cannot be negative
- Total price = quantity × unit_price

### 3. Customer
Entity representing a customer.

**Attributes:**
- `id`: Unique identifier
- `name`: Customer name
- `email`: Email address
- `phone`: Phone number
- `is_active`: Account status
- `loyalty_points`: Rewards points
- `shipping_addresses`: List of saved addresses
- `email_verified`: Email verification status

**Business Rules:**
- Email must be valid format
- Phone number validation
- Loyalty points cannot be negative
- Only one default shipping address

### 4. Product
Entity representing a product in inventory.

**Attributes:**
- `id`: Unique identifier
- `name`: Product name
- `description`: Product description
- `price`: Current price
- `stock_quantity`: Available stock
- `sku`: Stock keeping unit
- `category`: Product category
- `is_active`: Product status
- `low_stock_threshold`: Warning level

**Business Rules:**
- Price must be positive
- Stock cannot be negative
- Cannot modify inactive products
- Stock reservations for orders

### 5. ProductCategory (Enum)
Categorization for products.

**Values:** electronics, clothing, books, home, sports, other

## Testing Strategy

### Unit Tests
- Test each model in isolation
- Mock dependencies where needed
- Test all business rules
- Test edge cases and error conditions

### Test Coverage Goals
- 90%+ line coverage for domain models
- 100% branch coverage for business rules
- All public methods tested
- All exceptions tested

### TDD Workflow
1. **RED**: Write failing test
2. **GREEN**: Implement minimal code to pass
3. **REFACTOR**: Improve code while keeping tests green
4. **COMMIT**: Commit with descriptive message
