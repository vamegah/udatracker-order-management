#!/bin/bash

echo "🧪 Running Udatracker Phase 2 Tests (Services & Integration)"
echo "============================================================"

# Set Python path
export PYTHONPATH=./src:$PYTHONPATH

echo ""
echo "1. Running Repository Tests..."
echo "-------------------------------"
pytest tests/unit/infrastructure/ -v --tb=short --cov=src/udatracker/infrastructure --cov-report=term-missing

echo ""
echo "2. Running Service Tests..."
echo "---------------------------"
pytest tests/unit/application/ -v --tb=short --cov=src/udatracker/application --cov-report=term-missing

echo ""
echo "3. Running API Integration Tests..."
echo "------------------------------------"
pytest tests/integration/ -v --tb=short --cov=src/udatracker/api --cov-report=term-missing

echo ""
echo "4. Running Complete Integration Tests..."
echo "----------------------------------------"
pytest tests/integration/test_services_integration.py -v --tb=short

echo ""
echo "5. Running All Tests with Coverage..."
echo "--------------------------------------"
pytest tests/ -v --cov=src/udatracker \
    --cov-report=term-missing \
    --cov-report=html:coverage_phase2 \
    --cov-fail-under=85

echo ""
echo "✅ Phase 2 Testing Complete!"
echo "📊 Coverage report: file://$(pwd)/coverage_phase2/index.html"
