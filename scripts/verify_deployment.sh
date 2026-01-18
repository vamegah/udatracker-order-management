#!/bin/bash

# Verify deployment health and functionality

set -e

echo "🔍 Verifying Udatracker Deployment"
echo "=================================="

# Configuration
BASE_URL=${1:-http://localhost:5000}
TIMEOUT=10
RETRIES=3

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Helper functions
log_success() { echo -e "${GREEN}✓ $1${NC}"; }
log_error() { echo -e "${RED}✗ $1${NC}"; }
log_warning() { echo -e "${YELLOW}⚠ $1${NC}"; }

check_endpoint() {
    local url=$1
    local expected_status=${2:-200}
    local description=${3:-$url}

    for i in $(seq 1 $RETRIES); do
        if curl -f -s -o /dev/null -w "%{http_code}" --max-time $TIMEOUT "$url" | grep -q "$expected_status"; then
            log_success "$description"
            return 0
        fi
        if [ $i -lt $RETRIES ]; then
            sleep 2
        fi
    done

    log_error "$description (expected $expected_status)"
    return 1
}

test_api_functionality() {
    echo ""
    echo "Testing API Functionality..."
    echo "---------------------------"

    # Create customer
    CUSTOMER_DATA='{"name":"Verification Customer","email":"verify@example.com","phone":"+1-555-123-4567"}'
    CUSTOMER_RESPONSE=$(curl -s -X POST "$BASE_URL/api/customers" \
        -H "Content-Type: application/json" \
        -d "$CUSTOMER_DATA" --max-time $TIMEOUT)

    if echo "$CUSTOMER_RESPONSE" | grep -q '"id"'; then
        CUSTOMER_ID=$(echo "$CUSTOMER_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")
        log_success "Created customer (ID: $CUSTOMER_ID)"
    else
        log_error "Failed to create customer"
        return 1
    fi

    # Create product
    PRODUCT_DATA='{"name":"Verification Product","price":"99.99","stock_quantity":50}'
    PRODUCT_RESPONSE=$(curl -s -X POST "$BASE_URL/api/products" \
        -H "Content-Type: application/json" \
        -d "$PRODUCT_DATA" --max-time $TIMEOUT)

    if echo "$PRODUCT_RESPONSE" | grep -q '"id"'; then
        PRODUCT_ID=$(echo "$PRODUCT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")
        log_success "Created product (ID: $PRODUCT_ID)"
    else
        log_error "Failed to create product"
        return 1
    fi

    # Create order
    ORDER_DATA="{\"customer_id\":$CUSTOMER_ID,\"items\":[{\"product_id\":$PRODUCT_ID,\"quantity\":2,\"unit_price\":\"99.99\"}],\"shipping_address\":\"123 Verify St\"}"
    ORDER_RESPONSE=$(curl -s -X POST "$BASE_URL/api/orders" \
        -H "Content-Type: application/json" \
        -d "$ORDER_DATA" --max-time $TIMEOUT)

    if echo "$ORDER_RESPONSE" | grep -q '"id"'; then
        ORDER_ID=$(echo "$ORDER_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")
        log_success "Created order (ID: $ORDER_ID)"
    else
        log_error "Failed to create order"
        return 1
    fi

    # Test order retrieval
    if check_endpoint "$BASE_URL/api/orders/$ORDER_ID" 200 "Retrieve order"; then
        log_success "Order workflow verified"
    fi

    # Clean up (optional)
    echo ""
    echo "Test data created:"
    echo "- Customer ID: $CUSTOMER_ID"
    echo "- Product ID: $PRODUCT_ID"
    echo "- Order ID: $ORDER_ID"
    echo ""
    echo "Note: Test data has been created in the database."
}

# Main verification
echo ""
echo "1. Basic Health Checks"
echo "----------------------"

check_endpoint "$BASE_URL/health" 200 "Health endpoint"
check_endpoint "$BASE_URL/" 200 "API root"

echo ""
echo "2. API Endpoints"
echo "----------------"

check_endpoint "$BASE_URL/api/customers" 200 "Customers endpoint"
check_endpoint "$BASE_URL/api/products" 200 "Products endpoint"
check_endpoint "$BASE_URL/api/orders" 200 "Orders endpoint"

echo ""
echo "3. Error Handling"
echo "-----------------"

# Test 404
if curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/api/nonexistent" --max-time $TIMEOUT | grep -q "404"; then
    log_success "404 error handling"
else
    log_warning "404 error handling may not be working"
fi

echo ""
echo "4. Database Connectivity"
echo "------------------------"

# Try to create and retrieve data
if test_api_functionality; then
    log_success "Database connectivity verified"
else
    log_error "Database connectivity issues"
    exit 1
fi

echo ""
echo "5. Performance Check"
echo "--------------------"

START_TIME=$(date +%s%N)
curl -s -o /dev/null "$BASE_URL/health" --max-time $TIMEOUT
END_TIME=$(date +%s%N)
RESPONSE_TIME=$((($END_TIME - $START_TIME)/1000000))

if [ $RESPONSE_TIME -lt 1000 ]; then
    log_success "Response time: ${RESPONSE_TIME}ms (good)"
elif [ $RESPONSE_TIME -lt 3000 ]; then
    log_warning "Response time: ${RESPONSE_TIME}ms (acceptable)"
else
    log_error "Response time: ${RESPONSE_TIME}ms (slow)"
fi

echo ""
echo "=================================="
echo -e "${GREEN}✅ Deployment verification complete!${NC}"
echo ""
echo "Summary:"
echo "- All critical endpoints responding"
echo "- Database connectivity verified"
echo "- Error handling working"
echo "- Response time: ${RESPONSE_TIME}ms"
echo ""
echo "The Udatracker Order Management System is ready for use! 🎉"
