#!/bin/bash
set -e

echo "Starting Udatracker Order Management System..."

# Wait for database if needed
if [ -n "$DATABASE_HOST" ] && [ -n "$DATABASE_PORT" ]; then
    echo "Waiting for database at $DATABASE_HOST:$DATABASE_PORT..."
    while ! nc -z $DATABASE_HOST $DATABASE_PORT; do
        sleep 1
    done
    echo "Database is ready!"
fi

# Run database migrations
echo "Running database migrations..."
flask db upgrade || echo "Migrations failed or already up to date"

# Initialize database with sample data if in development
if [ "$FLASK_ENV" = "development" ]; then
    echo "Initializing development database..."
    python -c "
from udatracker.api.app import create_app
from udatracker.core.config import DevelopmentConfig
app = create_app(config_class=DevelopmentConfig)
with app.app_context():
    from udatracker.core.database import db
    from udatracker.core.database_models import Customer, Product, Order, OrderItem
    from udatracker.core.database_models import ProductCategory
    from decimal import Decimal

    # Create sample data if database is empty
    if Customer.query.count() == 0:
        print('Creating sample data...')

        # Create customers
        customers = [
            Customer(name='John Doe', email='john@example.com', phone='+1-555-123-4567'),
            Customer(name='Jane Smith', email='jane@example.com', phone='+1-555-987-6543'),
            Customer(name='Acme Corp', email='orders@acme.com', phone='+1-800-555-1234')
        ]
        db.session.add_all(customers)

        # Create products
        products = [
            Product(name='Premium Laptop', description='High-performance laptop',
                   price=Decimal('1299.99'), stock_quantity=50, sku='LAP-PRO-001',
                   category=ProductCategory.ELECTRONICS, weight_kg=2.1),
            Product(name='Wireless Mouse', description='Ergonomic wireless mouse',
                   price=Decimal('49.99'), stock_quantity=100, sku='ACC-MOU-001',
                   category=ProductCategory.ELECTRONICS, weight_kg=0.15),
            Product(name='Office Chair', description='Ergonomic office chair',
                   price=Decimal('299.99'), stock_quantity=25, sku='FUR-CHA-001',
                   category=ProductCategory.HOME, weight_kg=15.0),
            Product(name='Programming Book', description='Python programming guide',
                   price=Decimal('39.99'), stock_quantity=200, sku='EDU-BOK-001',
                   category=ProductCategory.BOOKS, weight_kg=0.5)
        ]
        db.session.add_all(products)

        db.session.commit()
        print('Sample data created successfully!')
    else:
        print('Database already contains data, skipping sample data creation.')
    "
fi

# Start the application
echo "Starting Flask application..."
if [ "$FLASK_ENV" = "production" ]; then
    # Production: use gunicorn
    exec gunicorn \
        --bind 0.0.0.0:5000 \
        --workers 4 \
        --threads 2 \
        --access-logfile /app/logs/access.log \
        --error-logfile /app/logs/error.log \
        --capture-output \
        --log-level info \
        "udatracker.api.app:create_app()"
else
    # Development: use Flask development server
    export FLASK_APP=src/udatracker/api/app.py
    export FLASK_DEBUG=1
    exec flask run --host=0.0.0.0 --port=5000
fi
