#!/bin/bash

echo "🧪 Running Udatracker Phase 1 Tests (Domain Models)"
echo "==================================================="

# Set Python path
export PYTHONPATH=./src:$PYTHONPATH

echo ""
echo "1. Running Order Model Tests..."
echo "-------------------------------"
pytest tests/unit/domain/test_order_model.py -v --tb=short

echo ""
echo "2. Running Customer Model Tests..."
echo "----------------------------------"
pytest tests/unit/domain/test_customer_model.py -v --tb=short

echo ""
echo "3. Running Product Model Tests..."
echo "---------------------------------"
pytest tests/unit/domain/test_product_model.py -v --tb=short

echo ""
echo "4. Running All Tests with Coverage..."
echo "--------------------------------------"
pytest tests/unit/domain/ -v --cov=src/udatracker/domain \
    --cov-report=term-missing \
    --cov-report=html:coverage_domain \
    --cov-fail-under=90

echo ""
echo "✅ Phase 1 Testing Complete!"
echo "📊 Coverage report: file://$(pwd)/coverage_domain/index.html"
