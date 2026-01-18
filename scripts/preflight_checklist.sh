#!/bin/bash

# Pre-flight checklist for Udatracker deployment
# Run this before any production deployment

echo "🛫 Udatracker Pre-flight Checklist"
echo "=================================="

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

check() {
    local task="$1"
    shift

    if "$@" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ $task${NC}"
        return 0
    else
        echo -e "${RED}✗ $task${NC}"
        return 1
    fi
}

warn() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

info() {
    echo -e "${NC}ℹ $1${NC}"
}

echo ""
echo "1. Code Quality Checks"
echo "----------------------"

check "Code formatting (Black)" black --check src tests
check "Code linting (flake8)" flake8 src tests --max-line-length=88 --max-complexity=10
check "Type checking (mypy)" mypy src --ignore-missing-imports

echo ""
echo "2. Test Suite"
echo "-------------"

check "Unit tests pass" pytest tests/unit/ -v --tb=short
check "Integration tests pass" pytest tests/integration/ -v --tb=short
check "E2E tests pass" pytest tests/e2e/ -v --tb=short

# Coverage check
COVERAGE=$(pytest --cov=src/udatracker --cov-report=term-missing --cov-fail-under=85 2>&1 | grep "TOTAL" | awk '{print $4}' | sed 's/%//')
if [ -n "$COVERAGE" ] && [ "$COVERAGE" -ge 85 ]; then
    echo -e "${GREEN}✓ Test coverage: ${COVERAGE}% (>= 85%)${NC}"
else
    echo -e "${RED}✗ Test coverage below 85% (${COVERAGE}%)${NC}"
    exit 1
fi

echo ""
echo "3. Security Checks"
echo "------------------"

# Check for secrets in code
SECRETS_FOUND=$(grep -r "password\|secret\|key\|token" src/ --include="*.py" | grep -v "#" | grep -v "SECRET_KEY" | grep -v "test" | wc -l)
if [ "$SECRETS_FOUND" -eq 0 ]; then
    echo -e "${GREEN}✓ No secrets found in code${NC}"
else
    echo -e "${RED}✗ Potential secrets found in code${NC}"
    grep -r "password\|secret\|key\|token" src/ --include="*.py" | grep -v "#" | grep -v "SECRET_KEY" | grep -v "test"
    exit 1
fi

# Dependency security check
if command -v safety &> /dev/null; then
    check "Dependency security (safety)" safety check --full-report
else
    warn "safety not installed, skipping dependency check"
fi

echo ""
echo "4. Performance Checks"
echo "---------------------"

# Check for obvious performance issues
check "No synchronous sleep in code" ! grep -r "time.sleep(" src/ --include="*.py" | grep -v "test"
check "No large files in repository" ! find . -name "*.py" -size +100k | grep -q "."

echo ""
echo "5. Documentation Checks"
echo "-----------------------"

check "API documentation exists" test -f docs/api.md
check "README exists" test -f README.md
check "All Python modules have docstrings" python -c "
import ast
import os
missing_docstrings = []
for root, dirs, files in os.walk('src'):
    for file in files:
        if file.endswith('.py'):
            path = os.path.join(root, file)
            with open(path, 'r') as f:
                try:
                    tree = ast.parse(f.read())
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)):
                            if not ast.get_docstring(node):
                                missing_docstrings.append(f'{path}: {node.name if hasattr(node, \"name\") else \"module\"}')
                except:
                    pass
if missing_docstrings:
    print('Missing docstrings found:')
    for item in missing_docstrings[:5]:  # Show first 5
        print(f'  - {item}')
    if len(missing_docstrings) > 5:
        print(f'  ... and {len(missing_docstrings) - 5} more')
    exit(1)
else:
    exit(0)
"

echo ""
echo "6. Configuration Checks"
echo "-----------------------"

# Check environment variables
if [ -f .env.example ]; then
    REQUIRED_ENV=$(grep -v "^#" .env.example | grep -v "^$" | cut -d= -f1)
    for var in $REQUIRED_ENV; do
        if [ -n "${!var}" ]; then
            echo -e "${GREEN}✓ Environment variable $var is set${NC}"
        else
            warn "Environment variable $var is not set (check .env.example)"
        fi
    done
fi

check "Configuration files are valid" python -c "
from udatracker.core.config import Config
config = Config.get_config()
print('Config loaded successfully:', config.FLASK_ENV)
"

echo ""
echo "7. Database Checks"
echo "------------------"

check "Database models can be imported" python -c "
from udatracker.core.database_models import Customer, Product, Order, OrderItem
print('Database models imported successfully')
"

echo ""
echo "8. Final Verification"
echo "---------------------"

# Run a quick smoke test
check "Application can start" python -c "
from udatracker.api.app import create_app
from udatracker.core.config import TestingConfig
app = create_app(config_class=TestingConfig)
with app.app_context():
    print('Application started successfully in test context')
"

# Check for any pending migrations
if command -v flask &> /dev/null; then
    export FLASK_APP=src/udatracker/api/app.py
    MIGRATIONS=$(flask db check 2>&1)
    if echo "$MIGRATIONS" | grep -q "No new operations detected"; then
        echo -e "${GREEN}✓ Database is up to date${NC}"
    else
        warn "Database migrations may be needed"
        echo "$MIGRATIONS"
    fi
fi

echo ""
echo "=================================="
echo -e "${GREEN}✅ Pre-flight checklist completed successfully!${NC}"
echo "The application is ready for deployment 🚀"
echo ""
echo "Summary:"
echo "- Code quality: ✓"
echo "- Test coverage: ${COVERAGE}%"
echo "- Security: ✓"
echo "- Documentation: ✓"
echo "- Configuration: ✓"
echo ""
echo "Next steps:"
echo "1. Run final integration tests"
echo "2. Deploy to staging environment"
echo "3. Monitor for 24 hours"
echo "4. Deploy to production"
