# Udatracker Order Management API

## Base URL
```
http://localhost:5000/api
```

## Authentication
> **Note:** No authentication required for development. In production, use JWT tokens.

---

## Endpoints

### Orders

#### Create Order
`POST /orders`

**Request Body:**
```json
{
    "customer_id": 1,
    "items": [
        {
            "product_id": 1,
            "quantity": 2,
            "unit_price": "99.99"
        }
    ],
    "shipping_address": "123 Main St, Anytown, USA",
    "discount_code": "SAVE10"
}
```

**Response (201 Created):**
```json
{
    "id": 1,
    "customer_id": 1,
    "status": "pending",
    "total_amount": "199.98",
    "items": [...],
    "shipping_address": "123 Main St, Anytown, USA",
    "order_date": "2024-01-15T10:30:00",
    "created_at": "2024-01-15T10:30:00",
    "updated_at": "2024-01-15T10:30:00"
}
```

#### Get Order
`GET /orders/{id}`

**Response (200 OK):**
```json
{
    "id": 1,
    "customer_id": 1,
    "status": "pending",
    "total_amount": "199.98",
    ...
}
```

#### Get Orders with Filters
`GET /orders`

**Query Parameters:**
- `status`: Filter by status (pending, confirmed, processing, shipped, delivered, cancelled)
- `customer_id`: Filter by customer ID
- `start_date`, `end_date`: Filter by date range (ISO format)
- `limit`: Limit results (default: 10)

#### Update Order Status
`PATCH /orders/{id}/status`

**Request Body:**
```json
{
    "status": "confirmed"
}
```

#### Cancel Order
`POST /orders/{id}/cancel`

**Request Body (optional):**
```json
{
    "reason": "Customer request"
}
```

#### Ship Order
`POST /orders/{id}/ship`

**Request Body:**
```json
{
    "tracking_number": "TRACK123"
}
```

#### Deliver Order
`POST /orders/{id}/deliver`

#### Add Item to Order
`POST /orders/{id}/items`

**Request Body:**
```json
{
    "product_id": 2,
    "quantity": 1,
    "unit_price": "49.99"
}
```

#### Remove Item from Order
`DELETE /orders/{id}/items/{sku}`

#### Apply Discount
`POST /orders/{id}/discount`

**Request Body:**
```json
{
    "discount_amount": "10.00"
}
```

#### Get Order Total with Tax
`GET /orders/{id}/total`

**Query Parameters:**
- `tax_rate`: Tax rate (default: 0.0825 for 8.25%)

**Response:**
```json
{
    "order_id": 1,
    "subtotal": "199.98",
    "tax": "16.50",
    "total": "216.48"
}
```

#### Get Order Statistics
`GET /orders/statistics`

**Response:**
```json
{
    "total_orders": 100,
    "pending_orders": 10,
    "completed_orders": 90,
    "completion_rate": 90.0
}
```

---

### Products

#### Create Product
`POST /products`

**Request Body:**
```json
{
    "name": "Laptop",
    "description": "High-performance laptop",
    "price": "999.99",
    "stock_quantity": 50,
    "sku": "LAP-001",
    "category": "electronics",
    "weight_kg": 2.5,
    "dimensions": "15x10x1 inches"
}
```

#### Get Products with Filters
`GET /products`

**Query Parameters:**
- `category`: Filter by category
- `min_price`, `max_price`: Filter by price range
- `search`: Search by name
- `in_stock`: Only show in-stock products
- `low_stock`: Only show low-stock products

#### Update Product Stock
`PATCH /products/{id}/stock`

**Request Body:**
```json
{
    "quantity": 25
}
```

#### Update Product Price
`PATCH /products/{id}/price`

**Request Body:**
```json
{
    "price": "1099.99"
}
```

---

### Customers

#### Create Customer
`POST /customers`

**Request Body:**
```json
{
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1-555-123-4567"
}
```

#### Get Customers with Filters
`GET /customers`

**Query Parameters:**
- `search`: Search by name
- `active`: Only show active customers
- `top_loyalty`: Show top customers by loyalty points

#### Update Customer Email
`PATCH /customers/{id}/email`

**Request Body:**
```json
{
    "email": "new@example.com"
}
```

#### Add Shipping Address
`POST /customers/{id}/addresses`

**Request Body:**
```json
{
    "street": "123 Main St",
    "city": "Anytown",
    "state": "CA",
    "zip_code": "12345",
    "country": "USA",
    "is_default": true
}
```

#### Verify Customer Email
`POST /customers/{id}/verify-email`

---

### Health Check

`GET /health`

**Response:**
```json
{
    "status": "healthy",
    "service": "udatracker"
}
```

---

## Error Responses

- **400 Bad Request**
    ```json
    { "error": "Validation error message" }
    ```
- **404 Not Found**
    ```json
    { "error": "Resource not found" }
    ```
- **409 Conflict**
    ```json
    { "error": "Cannot perform action due to current state" }
    ```
- **500 Internal Server Error**
    ```json
    { "error": "Internal server error" }
    ```

---

## Status Codes

- **200 OK:** Request successful
- **201 Created:** Resource created successfully
- **400 Bad Request:** Invalid request data
- **404 Not Found:** Resource not found
- **409 Conflict:** Business rule violation
- **500 Internal Server Error:** Server error
