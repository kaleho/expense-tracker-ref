# Deployment Fixes Summary

## Overview

This document summarizes the critical fixes applied to resolve runtime deployment issues with the Expense Tracker application. The primary issue was a routing mismatch between the nginx reverse proxy and the FastAPI backend, along with incomplete WebSocket support.

## Issues Resolved

### 1. API Routing Mismatch (Critical)

**Symptom**: 404 errors when accessing API endpoints through nginx on port 8080.

**Root Cause**:
- Nginx was configured to proxy `/api/*` requests to the backend
- FastAPI routes were mounted without the `/api` prefix
- Result: Requests to `http://localhost:8080/api/expenses` were forwarded to `http://backend:8000/api/expenses`, but FastAPI only had routes at `http://backend:8000/expenses`

**Fix Applied**:
```python
# backend/app/main.py
app.include_router(auth_router, prefix="/api")
app.include_router(expenses_router, prefix="/api")
app.include_router(categories_router, prefix="/api")
app.include_router(budgets_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
```

**Impact**: All API endpoints now correctly respond at `/api/{router_path}`.

### 2. WebSocket Support for Tunnel and HMR (Critical)

**Symptom**: Tunnel container unable to establish connection; Vite HMR not working.

**Root Cause**:
- Nginx proxy timeout too short for long-lived WebSocket connections
- Vite HMR not configured to use nginx as proxy
- Missing file watching configuration for Docker volumes

**Fix Applied**:

**nginx/nginx.conf**:
```nginx
# Added to both /api/ and / locations
proxy_read_timeout 86400;  # 24 hours for WebSocket connections
```

**frontend/vite.config.ts**:
```typescript
server: {
  host: '0.0.0.0',
  port: 5173,
  watch: {
    usePolling: true,  // Required for Docker volumes
  },
  hmr: {
    host: 'localhost',
    clientPort: 8080,  // Use nginx port for HMR
  },
}
```

**Impact**: WebSocket connections now properly maintained; Vite HMR works through nginx proxy.

### 3. Documentation Corrections

**Symptom**: Documentation showed incorrect API endpoint URLs.

**Fix Applied**: Updated README.md to reflect:
- API docs at `http://localhost:8080/docs` (not 8000)
- All endpoints prefixed with `/api`

## Files Modified

1. ✅ `backend/app/main.py` - Added `/api` prefix to all routers
2. ✅ `nginx/nginx.conf` - Enhanced WebSocket support and proxy timeouts
3. ✅ `frontend/vite.config.ts` - Configured HMR for Docker/nginx setup
4. ✅ `README.md` - Corrected API documentation
5. ✅ Created `RUNTIME_FIXES.md` - Technical details
6. ✅ Created `verify-deployment.sh` - Deployment verification script

## Verification Steps

After starting the application with `docker-compose up --build`, verify:

```bash
# Run the automated verification script
./verify-deployment.sh

# Or manually test:
# 1. Frontend accessible
curl http://localhost:8080

# 2. API health check
curl http://localhost:8080/api/auth/health

# 3. API documentation
curl http://localhost:8080/docs

# 4. OpenAPI schema
curl http://localhost:8080/openapi.json
```

## Architecture Flow

```
Browser (http://localhost:8080)
    ↓
Nginx Reverse Proxy (port 8080)
    ├─→ /api/*     → Backend (FastAPI on port 8000)
    ├─→ /docs      → Backend (FastAPI on port 8000)
    └─→ /*         → Frontend (Vite on port 5173)
         ↓
    Database (PostgreSQL on port 5432)
```

## Key Endpoints After Fixes

| Endpoint | Service | Description |
|----------|---------|-------------|
| `http://localhost:8080/` | Frontend | React application |
| `http://localhost:8080/api/auth/health` | Backend | Health check |
| `http://localhost:8080/api/expenses` | Backend | Expenses API |
| `http://localhost:8080/api/categories` | Backend | Categories API |
| `http://localhost:8080/api/budgets` | Backend | Budgets API |
| `http://localhost:8080/api/analytics` | Backend | Analytics API |
| `http://localhost:8080/docs` | Backend | Interactive API docs |
| `http://localhost:8080/openapi.json` | Backend | OpenAPI schema |

## Frontend Configuration

The frontend uses `/api` as the base URL (configured in docker-compose.yml):

```yaml
environment:
  VITE_API_URL: /api
```

The API client (`frontend/src/lib/api.ts`) automatically uses this base URL, so all axios requests are correctly routed:

```typescript
// api.get('/expenses') → http://localhost:8080/api/expenses
// api.post('/budgets') → http://localhost:8080/api/budgets
```

## Troubleshooting

### Issue: Still getting 404 on API calls

**Check**:
1. Verify backend container is running: `docker-compose ps`
2. Check backend logs: `docker-compose logs backend`
3. Confirm routes are registered: `curl http://localhost:8080/openapi.json`

### Issue: WebSocket connection fails

**Check**:
1. Nginx container is running: `docker-compose ps nginx`
2. Nginx logs: `docker-compose logs nginx`
3. WebSocket headers: `curl -I -H "Connection: Upgrade" -H "Upgrade: websocket" http://localhost:8080`

### Issue: Vite HMR not working

**Check**:
1. Frontend container logs: `docker-compose logs frontend`
2. Browser console for WebSocket errors
3. Verify `clientPort: 8080` in vite.config.ts

### Issue: Database connection errors

**Check**:
1. Database container health: `docker-compose ps db`
2. Database logs: `docker-compose logs db`
3. Backend can connect: `docker-compose exec backend python -c "from app.core.database import engine; engine.connect()"`

## Performance Considerations

- **WebSocket Timeout**: Set to 24 hours to support long-lived connections
- **File Watching**: Uses polling (slightly higher CPU usage) for reliable Docker volume watching
- **HMR**: Routes through nginx (minimal latency impact)

## Production Deployment Notes

For production deployment, consider:

1. **Build Frontend**: Use `npm run build` and serve static files instead of Vite dev server
2. **WebSocket Timeout**: Adjust `proxy_read_timeout` based on actual needs
3. **File Watching**: Disable polling in production builds
4. **HMR**: Not needed in production
5. **CORS**: Restrict `CORS_ORIGINS` to specific domains
6. **HTTPS**: Add SSL/TLS termination at nginx

## Success Criteria

✅ All containers start successfully
✅ Frontend loads at http://localhost:8080
✅ API health endpoint responds
✅ API documentation accessible
✅ WebSocket connections maintained
✅ Vite HMR works during development
✅ No 404 errors on API calls

## Contact & Support

For issues:
1. Check `docker-compose logs` for all containers
2. Run `./verify-deployment.sh` for diagnostics
3. Review this document for common issues
4. Check the main README.md for setup instructions
