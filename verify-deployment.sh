#!/bin/bash

echo "🔍 Verifying Expense Tracker Deployment..."
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check if a URL is accessible
check_url() {
    local url=$1
    local description=$2
    local expected_status=${3:-200}

    echo -n "Checking $description... "

    response=$(curl -s -o /dev/null -w "%{http_code}" "$url" 2>/dev/null)

    if [ "$response" = "$expected_status" ]; then
        echo -e "${GREEN}✓ OK${NC} (HTTP $response)"
        return 0
    else
        echo -e "${RED}✗ FAILED${NC} (HTTP $response, expected $expected_status)"
        return 1
    fi
}

# Function to check if WebSocket upgrade is supported
check_websocket() {
    local url=$1
    local description=$2

    echo -n "Checking $description... "

    response=$(curl -s -I -H "Connection: Upgrade" -H "Upgrade: websocket" "$url" 2>/dev/null | grep -i "upgrade")

    if [ ! -z "$response" ]; then
        echo -e "${GREEN}✓ WebSocket supported${NC}"
        return 0
    else
        echo -e "${YELLOW}⚠ WebSocket upgrade headers not found${NC}"
        return 1
    fi
}

# Function to check if a Docker container is running
check_container() {
    local container_pattern=$1
    local description=$2

    echo -n "Checking $description container... "

    container=$(docker ps --filter "name=$container_pattern" --format "{{.Names}}" | head -1)

    if [ ! -z "$container" ]; then
        status=$(docker inspect --format='{{.State.Status}}' "$container" 2>/dev/null)
        if [ "$status" = "running" ]; then
            echo -e "${GREEN}✓ Running${NC} ($container)"
            return 0
        else
            echo -e "${RED}✗ Not running${NC} (status: $status)"
            return 1
        fi
    else
        echo -e "${RED}✗ Not found${NC}"
        return 1
    fi
}

echo "=== Container Status ==="
echo ""

check_container "db" "Database (PostgreSQL)"
check_container "backend" "Backend (FastAPI)"
check_container "frontend" "Frontend (React/Vite)"
check_container "nginx" "Nginx Reverse Proxy"

echo ""
echo "=== Endpoint Verification ==="
echo ""

# Wait a moment for services to fully start
sleep 2

# Check frontend
check_url "http://localhost:8080" "Frontend (main page)"

# Check API root
check_url "http://localhost:8080/api/auth/health" "API health endpoint" "200"

# Check API docs
check_url "http://localhost:8080/docs" "API documentation"

# Check OpenAPI schema
check_url "http://localhost:8080/openapi.json" "OpenAPI schema"

echo ""
echo "=== WebSocket Support ==="
echo ""

check_websocket "http://localhost:8080" "Nginx WebSocket support"

echo ""
echo "=== Database Connection ==="
echo ""

# Try to connect to the database from backend container
backend_container=$(docker ps --filter "name=backend" --format "{{.Names}}" | head -1)

if [ ! -z "$backend_container" ]; then
    echo -n "Checking database connectivity from backend... "

    db_check=$(docker exec "$backend_container" python -c "
from app.core.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1'))
        print('SUCCESS')
except Exception as e:
    print(f'FAILED: {e}')
" 2>&1)

    if echo "$db_check" | grep -q "SUCCESS"; then
        echo -e "${GREEN}✓ Database connected${NC}"
    else
        echo -e "${RED}✗ Database connection failed${NC}"
        echo "  Error: $db_check"
    fi
else
    echo -e "${YELLOW}⚠ Backend container not found, skipping database check${NC}"
fi

echo ""
echo "=== Summary ==="
echo ""
echo "If all checks passed, the application should be fully functional at:"
echo "  🌐 Frontend: http://localhost:8080"
echo "  📚 API Docs: http://localhost:8080/docs"
echo ""
echo "Common next steps:"
echo "  1. Configure Auth0 credentials in .env file"
echo "  2. Sign in with Auth0 to test authentication"
echo "  3. Create expenses and test all features"
echo ""
