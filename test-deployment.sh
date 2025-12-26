#!/bin/bash

# Comprehensive Deployment Test Script
# Tests all aspects of the expense tracker application

set -e

if [ -z "$WORKFLOW_ID" ]; then
    export WORKFLOW_ID="workflow"
fi

echo "🧪 Testing Expense Tracker Deployment"
echo "====================================="
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

pass_count=0
fail_count=0

# Test function
test_endpoint() {
    local name=$1
    local url=$2
    local expected_code=${3:-200}
    local max_retries=5
    local retry=0

    while [ $retry -lt $max_retries ]; do
        response=$(curl -s -o /dev/null -w "%{http_code}" "$url" 2>/dev/null || echo "000")

        if [ "$response" = "$expected_code" ]; then
            echo -e "${GREEN}✅ PASS${NC} - $name (HTTP $response)"
            ((pass_count++))
            return 0
        fi

        retry=$((retry + 1))
        sleep 2
    done

    echo -e "${RED}❌ FAIL${NC} - $name (Expected: $expected_code, Got: $response)"
    ((fail_count++))
    return 1
}

# Test container health
test_container_health() {
    local container=$1
    local container_name="${WORKFLOW_ID}-${container}"

    health=$(docker inspect --format='{{.State.Health.Status}}' "$container_name" 2>/dev/null || echo "not running")

    if [ "$health" = "healthy" ]; then
        echo -e "${GREEN}✅ PASS${NC} - Container: $container (healthy)"
        ((pass_count++))
        return 0
    else
        echo -e "${RED}❌ FAIL${NC} - Container: $container ($health)"
        ((fail_count++))
        return 1
    fi
}

echo "📦 Container Health Tests"
echo "-------------------------"
test_container_health "db"
test_container_health "backend"
test_container_health "frontend"
test_container_health "workspace"
echo ""

echo "🌐 HTTP Endpoint Tests"
echo "----------------------"
test_endpoint "Frontend Root" "http://localhost:8080/"
test_endpoint "Backend Health" "http://localhost:8080/api/auth/health"
test_endpoint "API Documentation" "http://localhost:8080/docs"
test_endpoint "OpenAPI Schema" "http://localhost:8080/openapi.json"
test_endpoint "Redoc Documentation" "http://localhost:8080/redoc"
echo ""

echo "🔌 Service Connectivity Tests"
echo "------------------------------"

# Test if we can reach backend directly (for debugging)
if docker exec ${WORKFLOW_ID}-backend curl -sf http://localhost:8000/api/auth/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ PASS${NC} - Backend internal health check"
    ((pass_count++))
else
    echo -e "${RED}❌ FAIL${NC} - Backend internal health check"
    ((fail_count++))
fi

# Test if we can reach frontend directly
if docker exec ${WORKFLOW_ID}-frontend wget -q -O /dev/null http://localhost:5173/ 2>/dev/null; then
    echo -e "${GREEN}✅ PASS${NC} - Frontend internal health check"
    ((pass_count++))
else
    echo -e "${RED}❌ FAIL${NC} - Frontend internal health check"
    ((fail_count++))
fi

# Test database connectivity
if docker exec ${WORKFLOW_ID}-backend python -c "from app.core.database import engine; engine.connect()" 2>/dev/null; then
    echo -e "${GREEN}✅ PASS${NC} - Database connectivity from backend"
    ((pass_count++))
else
    echo -e "${RED}❌ FAIL${NC} - Database connectivity from backend"
    ((fail_count++))
fi

echo ""

echo "🔍 Configuration Tests"
echo "----------------------"

# Test if .env exists
if [ -f .env ]; then
    echo -e "${GREEN}✅ PASS${NC} - .env file exists"
    ((pass_count++))

    # Check if Auth0 is configured
    if grep -q "dev-example.auth0.com" .env; then
        echo -e "${YELLOW}⚠️  WARN${NC} - Using default Auth0 configuration (needs update)"
    else
        echo -e "${GREEN}✅ PASS${NC} - Auth0 appears to be configured"
        ((pass_count++))
    fi
else
    echo -e "${RED}❌ FAIL${NC} - .env file not found"
    ((fail_count++))
fi

echo ""

echo "📊 Results Summary"
echo "=================="
echo ""
echo -e "Tests Passed: ${GREEN}${pass_count}${NC}"
echo -e "Tests Failed: ${RED}${fail_count}${NC}"
echo ""

if [ $fail_count -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed!${NC}"
    echo ""
    echo "✅ Application is fully functional"
    echo ""
    echo "Next steps:"
    echo "1. Access the application at http://localhost:8080"
    echo "2. Configure Auth0 credentials in .env (if not done)"
    echo "3. Sign in and start tracking expenses!"
    echo ""
    exit 0
else
    echo -e "${RED}❌ Some tests failed${NC}"
    echo ""
    echo "Troubleshooting:"
    echo "1. Check logs: docker-compose logs"
    echo "2. Check container status: docker-compose ps"
    echo "3. Review DEPLOYMENT_SUCCESS.md for help"
    echo ""

    # Show recent logs from failed services
    echo "Recent logs from services:"
    echo "--------------------------"
    docker-compose logs --tail=20

    exit 1
fi
