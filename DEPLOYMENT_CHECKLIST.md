# Deployment Checklist

Use this checklist to verify the expense tracker application is properly configured and ready to run.

## Pre-Deployment Checks

### ✅ Directory Structure
- [ ] `/workspace/backend/` exists with Dockerfile
- [ ] `/workspace/frontend/` exists with Dockerfile
- [ ] `/workspace/nginx/` exists with Dockerfile and nginx.conf
- [ ] `/workspace/docker-compose.yml` present
- [ ] `/workspace/.env.example` present

### ✅ Docker Configuration Files

#### Backend Dockerfile
- [ ] Based on `python:3.11-slim`
- [ ] Installs gcc, postgresql-client, **curl**
- [ ] Copies requirements.txt
- [ ] Exposes port 8000
- [ ] Runs uvicorn

#### Frontend Dockerfile
- [ ] Based on `node:20-alpine`
- [ ] Copies package files
- [ ] Runs npm install
- [ ] Exposes port 5173
- [ ] Runs `npm run dev`

#### Nginx Dockerfile
- [ ] Based on `nginx:alpine`
- [ ] Copies nginx.conf
- [ ] Exposes port 8080
- [ ] Runs nginx daemon

### ✅ Nginx Configuration
- [ ] `events` block with worker_connections
- [ ] `http` block with MIME types
- [ ] Upstream for backend (backend:8000)
- [ ] Upstream for frontend (frontend:5173)
- [ ] Server listening on port 8080
- [ ] Location `/api` → backend
- [ ] Location `/docs` → backend
- [ ] Location `/` → frontend
- [ ] WebSocket upgrade headers

### ✅ Docker Compose Configuration

#### Services Defined
- [ ] db (postgres:16-alpine)
- [ ] backend
- [ ] frontend
- [ ] nginx

#### Port Mappings
- [ ] ONLY nginx exposes port 8080
- [ ] No ports exposed for db, backend, frontend

#### Health Checks
- [ ] db: pg_isready
- [ ] backend: curl localhost:8000
- [ ] nginx: wget localhost:8080

#### Dependencies
- [ ] backend depends_on db (service_healthy)
- [ ] frontend depends_on backend
- [ ] nginx depends_on backend (service_healthy) and frontend

#### Environment Variables
- [ ] Backend: DATABASE_URL, AUTH0_* configured
- [ ] Frontend: VITE_AUTH0_*, VITE_API_URL=/api
- [ ] Backend: CORS_ORIGINS="*"

### ✅ Documentation Files
- [ ] README.md (updated with port 8080)
- [ ] ARCHITECTURE.md (includes nginx)
- [ ] API_REFERENCE.md (base URL: /api)
- [ ] SETUP.md
- [ ] QUICK_START.md
- [ ] DEPLOYMENT_NOTES.md
- [ ] CHANGELOG.md
- [ ] RUNTIME_FIX_SUMMARY.md
- [ ] DEPLOYMENT_CHECKLIST.md (this file)

## Auth0 Configuration

### ✅ Auth0 API Setup
- [ ] API created in Auth0 dashboard
- [ ] Identifier: `https://expense-tracker-api` (or custom)
- [ ] Signing Algorithm: RS256
- [ ] Note: API Audience value

### ✅ Auth0 Application Setup
- [ ] Application type: Single Page Application
- [ ] Callback URLs: `http://localhost:8080`
- [ ] Logout URLs: `http://localhost:8080`
- [ ] Allowed Web Origins: `http://localhost:8080`
- [ ] Note: Domain (without https://)
- [ ] Note: Client ID

### ✅ Environment File
- [ ] Copied .env.example to .env
- [ ] AUTH0_DOMAIN set (without https://)
- [ ] AUTH0_API_AUDIENCE set
- [ ] VITE_AUTH0_DOMAIN set (same as AUTH0_DOMAIN)
- [ ] VITE_AUTH0_CLIENT_ID set
- [ ] VITE_AUTH0_AUDIENCE set (same as AUTH0_API_AUDIENCE)
- [ ] NO VITE_API_URL (handled by proxy)

## Pre-Launch Verification

### ✅ File Syntax Check
```bash
# Check nginx config syntax
docker run --rm -v $(pwd)/nginx/nginx.conf:/etc/nginx/nginx.conf nginx nginx -t

# Validate docker-compose.yml
docker-compose config

# Check .env file exists
test -f .env && echo "✅ .env exists" || echo "❌ .env missing"
```

### ✅ Build Test
```bash
# Build all containers
docker-compose build

# Expected: All builds succeed
```

## Launch Sequence

### ✅ Start Services
```bash
# Start all services
docker-compose up -d

# Wait for services to be healthy (may take 1-2 minutes)
sleep 30

# Check status
docker-compose ps
```

### ✅ Expected Output
```
NAME                STATUS              PORTS
db                  Up (healthy)        5432/tcp
backend             Up (healthy)        8000/tcp
frontend            Up                  5173/tcp
nginx               Up (healthy)        0.0.0.0:8080->8080/tcp
```

## Post-Launch Verification

### ✅ Health Checks

#### Database
```bash
docker-compose exec db pg_isready -U postgres
# Expected: "postgres:5432 - accepting connections"
```

#### Backend
```bash
curl http://localhost:8080/api/auth/health
# Expected: {"status":"healthy"}
```

#### Frontend
```bash
curl -I http://localhost:8080/
# Expected: HTTP/1.1 200 OK
```

#### API Documentation
```bash
curl -I http://localhost:8080/docs
# Expected: HTTP/1.1 200 OK
```

### ✅ Nginx Routing

#### Test API Routing
```bash
curl -v http://localhost:8080/api/auth/health 2>&1 | grep -E "HTTP|status"
# Expected: HTTP/1.1 200 OK and {"status":"healthy"}
```

#### Test Frontend Routing
```bash
curl -I http://localhost:8080/ | grep HTTP
# Expected: HTTP/1.1 200 OK
```

#### Test Docs Routing
```bash
curl -I http://localhost:8080/docs | grep HTTP
# Expected: HTTP/1.1 200 OK
```

### ✅ Container Logs

#### No Error Messages
```bash
# Check for errors in last 50 lines of each service
docker-compose logs --tail=50 db | grep -i error
docker-compose logs --tail=50 backend | grep -i error
docker-compose logs --tail=50 frontend | grep -i error
docker-compose logs --tail=50 nginx | grep -i error

# Expected: No critical errors
```

### ✅ Network Connectivity

#### Inter-Service Communication
```bash
# Backend can reach database
docker-compose exec backend python -c "import psycopg2; conn = psycopg2.connect('postgresql://postgres:postgres@db:5432/expense_tracker'); print('✅ DB Connected')"

# Nginx can reach backend
docker-compose exec nginx wget -q -O- http://backend:8000/ | grep -q "Expense Tracker" && echo "✅ Nginx → Backend OK"

# Nginx can reach frontend
docker-compose exec nginx wget -q -O- http://frontend:5173/ && echo "✅ Nginx → Frontend OK"
```

## User Acceptance Testing

### ✅ Browser Access
- [ ] Open http://localhost:8080
- [ ] Landing page loads
- [ ] No console errors (F12 → Console)
- [ ] Auth0 login button visible

### ✅ Authentication Flow
- [ ] Click "Sign In / Sign Up"
- [ ] Redirected to Auth0
- [ ] Can create account or login
- [ ] Redirected back to dashboard
- [ ] User sees dashboard with default categories

### ✅ Core Functionality
- [ ] Can add an expense
- [ ] Expense appears in list
- [ ] Can edit an expense
- [ ] Can delete an expense
- [ ] Can filter expenses
- [ ] Can search expenses
- [ ] Charts display in Overview tab
- [ ] Can set budget
- [ ] Dark mode toggle works

### ✅ API Documentation
- [ ] Access http://localhost:8080/docs
- [ ] Swagger UI loads
- [ ] Can see all endpoints
- [ ] Can try "Health Check" endpoint
- [ ] Returns {"status":"healthy"}

## Performance Checks

### ✅ Response Times
```bash
# Measure response time for health check
time curl -s http://localhost:8080/api/auth/health > /dev/null
# Expected: < 100ms

# Measure response time for frontend
time curl -s -I http://localhost:8080/ > /dev/null
# Expected: < 200ms
```

### ✅ Resource Usage
```bash
# Check memory usage
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}"

# Expected: All containers under 500MB
```

## Security Checks

### ✅ Exposed Ports
```bash
# Only port 8080 should be exposed
docker-compose ps | grep -E "0.0.0.0.*->.*tcp" | grep -v 8080 && echo "❌ Unexpected ports exposed" || echo "✅ Only 8080 exposed"
```

### ✅ Environment Variables
```bash
# Sensitive values should not be in code
grep -r "auth0" /workspace/backend/app/ /workspace/frontend/src/ --include="*.py" --include="*.ts" --include="*.tsx" | grep -v "import.meta.env" | grep -v "settings." && echo "❌ Hardcoded secrets found" || echo "✅ No hardcoded secrets"
```

### ✅ CORS Configuration
```bash
# Check backend CORS is set to wildcard (safe with proxy)
docker-compose exec backend python -c "from app.core.config import settings; print(settings.cors_origins_list)" | grep -q "\*" && echo "✅ CORS configured for proxy" || echo "⚠️ Check CORS settings"
```

## Troubleshooting Reference

### If services won't start:
```bash
docker-compose down -v
docker-compose up --build
```

### If port 8080 in use:
```bash
lsof -i :8080
# Kill the process or change port in docker-compose.yml
```

### If authentication fails:
1. Verify .env values match Auth0 dashboard
2. Check Auth0 callback URLs are exactly `http://localhost:8080`
3. Ensure domain doesn't include `https://`

### If database connection fails:
```bash
docker-compose restart db
docker-compose logs db
```

### View all logs:
```bash
docker-compose logs -f
```

## Sign-Off

### ✅ Final Checklist
- [ ] All services healthy
- [ ] All health checks pass
- [ ] Application accessible on port 8080
- [ ] Authentication works
- [ ] Can add/edit/delete expenses
- [ ] No errors in logs
- [ ] Documentation complete
- [ ] .env configured
- [ ] Auth0 configured

### Ready for Production? (If applicable)
- [ ] SSL/TLS configured
- [ ] Domain name configured
- [ ] Auth0 production tenant
- [ ] Database backups configured
- [ ] Monitoring configured
- [ ] Log aggregation configured
- [ ] Secrets management configured
- [ ] Rate limiting enabled
- [ ] Security headers configured

---

**Deployment Status:** _______________

**Deployed By:** _______________

**Date:** _______________

**Notes:** _______________________________________________

_____________________________________________________

_____________________________________________________
