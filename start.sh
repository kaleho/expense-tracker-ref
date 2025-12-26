#!/bin/bash

set -e

echo "🚀 Starting Expense Tracker Application..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env with your Auth0 credentials before continuing."
    echo "   Required values:"
    echo "   - AUTH0_DOMAIN"
    echo "   - AUTH0_API_AUDIENCE"
    echo "   - VITE_AUTH0_DOMAIN"
    echo "   - VITE_AUTH0_CLIENT_ID"
    echo "   - VITE_AUTH0_AUDIENCE"
    echo ""
    read -p "Press Enter after updating .env to continue..."
fi

# Load environment variables
set -a
source .env
set +a

echo "🐳 Building and starting Docker containers..."
echo ""

# Use workflow ID if available for proper resource naming
if [ -z "$WORKFLOW_ID" ]; then
    export WORKFLOW_ID="workflow"
fi

# Stop any existing containers
echo "🛑 Stopping any existing containers..."
docker-compose down --remove-orphans 2>/dev/null || true

# Build and start services
echo "🔨 Building images..."
docker-compose build --no-cache

echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be healthy
echo ""
echo "⏳ Waiting for services to be healthy..."
echo ""

max_wait=120
elapsed=0
while [ $elapsed -lt $max_wait ]; do
    db_health=$(docker inspect --format='{{.State.Health.Status}}' ${WORKFLOW_ID}-db 2>/dev/null || echo "not found")
    backend_health=$(docker inspect --format='{{.State.Health.Status}}' ${WORKFLOW_ID}-backend 2>/dev/null || echo "not found")
    frontend_health=$(docker inspect --format='{{.State.Health.Status}}' ${WORKFLOW_ID}-frontend 2>/dev/null || echo "not found")
    workspace_health=$(docker inspect --format='{{.State.Health.Status}}' ${WORKFLOW_ID}-workspace 2>/dev/null || echo "not found")

    echo "  Database:  $db_health"
    echo "  Backend:   $backend_health"
    echo "  Frontend:  $frontend_health"
    echo "  Workspace: $workspace_health"

    if [ "$db_health" = "healthy" ] && [ "$backend_health" = "healthy" ] && [ "$frontend_health" = "healthy" ] && [ "$workspace_health" = "healthy" ]; then
        echo ""
        echo "✅ All services are healthy!"
        break
    fi

    sleep 5
    elapsed=$((elapsed + 5))
    echo ""
done

if [ $elapsed -ge $max_wait ]; then
    echo "❌ Services did not become healthy within ${max_wait}s"
    echo ""
    echo "📋 Container logs:"
    docker-compose logs --tail=50
    exit 1
fi

echo ""
echo "✅ Application is running!"
echo ""
echo "📝 Access the application:"
echo "   - Frontend: http://localhost:8080"
echo "   - API Docs: http://localhost:8080/docs"
echo "   - OpenAPI:  http://localhost:8080/openapi.json"
echo ""
echo "📊 View logs with: docker-compose logs -f"
echo "🛑 Stop with: docker-compose down"
echo ""
