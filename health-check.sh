#!/bin/bash

# Health Check Script for Expense Tracker Application
# This script verifies all services are running correctly

set -e

if [ -z "$WORKFLOW_ID" ]; then
    export WORKFLOW_ID="workflow"
fi

echo "🏥 Running Health Checks..."
echo ""

# Function to check if a URL is accessible
check_url() {
    local url=$1
    local name=$2
    local max_retries=10
    local retry=0

    while [ $retry -lt $max_retries ]; do
        if curl -sf "$url" > /dev/null 2>&1; then
            echo "✅ $name is accessible"
            return 0
        fi
        retry=$((retry + 1))
        sleep 2
    done

    echo "❌ $name is NOT accessible at $url"
    return 1
}

# Check container health
echo "📦 Container Health Status:"
echo ""

containers=("db" "backend" "frontend" "workspace")
all_healthy=true

for container in "${containers[@]}"; do
    container_name="${WORKFLOW_ID}-${container}"
    health=$(docker inspect --format='{{.State.Health.Status}}' "$container_name" 2>/dev/null || echo "not running")

    if [ "$health" = "healthy" ]; then
        echo "✅ $container: $health"
    else
        echo "❌ $container: $health"
        all_healthy=false
    fi
done

echo ""

if [ "$all_healthy" = false ]; then
    echo "❌ Some containers are not healthy"
    echo ""
    echo "📋 Showing logs for unhealthy containers:"
    for container in "${containers[@]}"; do
        container_name="${WORKFLOW_ID}-${container}"
        health=$(docker inspect --format='{{.State.Health.Status}}' "$container_name" 2>/dev/null || echo "not running")
        if [ "$health" != "healthy" ]; then
            echo ""
            echo "--- Logs for $container ---"
            docker logs --tail=30 "$container_name" 2>&1 || true
        fi
    done
    exit 1
fi

# Check service endpoints
echo "🌐 Service Endpoint Checks:"
echo ""

check_url "http://localhost:8080/" "Frontend (via nginx)"
check_url "http://localhost:8080/api/auth/health" "Backend health endpoint"
check_url "http://localhost:8080/docs" "API documentation"
check_url "http://localhost:8080/openapi.json" "OpenAPI schema"

echo ""
echo "✅ All health checks passed!"
echo ""
echo "🎉 Application is fully operational!"
echo ""
