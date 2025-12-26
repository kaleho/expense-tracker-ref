# Deployment Notes

## Runtime Issue Resolution

### Problem Identified
The tunnel service was configured to connect to `http://workflow-e7aa2076b3504779-workspace:8080`, but the application services were running on different ports:
- Frontend: port 5173
- Backend: port 8000
- No service on port 8080

This caused the tunnel to fail with connection errors.

### Solution Implemented
Added an Nginx reverse proxy to provide a unified entry point on port 8080.

## Architecture Changes

### New Service: Nginx Reverse Proxy

**Location:** `/workspace/nginx/`

**Files Added:**
- `nginx/Dockerfile` - Nginx container configuration
- `nginx/nginx.conf` - Reverse proxy routing rules

**Port Mapping:**
- External: 8080 (accessible from tunnel)
- Internal routing:
  - `/` → frontend:5173
  - `/api/*` → backend:8000
  - `/docs` → backend:8000
  - `/openapi.json` → backend:8000

### Updated Files

#### 1. `docker-compose.yml`
**Changes:**
- Added nginx service with health checks
- Updated backend CORS_ORIGINS to `"*"` (simplified since all traffic comes through proxy)
- Added curl to backend healthcheck dependencies
- Changed frontend VITE_API_URL to `/api` (relative path)
- Removed direct port exposure for backend and frontend (only nginx exposes 8080)

#### 2. `backend/Dockerfile`
**Changes:**
- Added curl installation for health checks

#### 3. `README.md`
**Changes:**
- Updated all references from port 5173 to port 8080
- Updated Auth0 callback URLs to use port 8080
- Updated access URLs to point to http://localhost:8080
- Updated troubleshooting section

#### 4. `.env.example`
**Changes:**
- Removed VITE_API_URL (now handled by proxy)

#### 5. `start.sh`
**Changes:**
- Added note about accessing application on port 8080

#### 6. `ARCHITECTURE.md`
**Changes:**
- Updated architecture diagram to show nginx proxy
- Added nginx to technology stack
- Added "Nginx Reverse Proxy" section explaining benefits and routing

#### 7. `API_REFERENCE.md`
**Changes:**
- Updated base URL to http://localhost:8080/api
- Added note about nginx proxy and /api prefix

## Benefits of This Approach

### 1. Single Entry Point
All services accessible through one port (8080), simplifying:
- Firewall rules
- Tunnel configuration
- Load balancer setup
- SSL/TLS termination

### 2. Production-Ready Architecture
This setup mirrors production deployments where:
- Nginx handles SSL termination
- Static assets served efficiently
- API requests proxied to backend
- WebSocket support available

### 3. Simplified CORS
All requests appear to come from the same origin, eliminating CORS issues.

### 4. Path-Based Routing
Clear separation of concerns:
- UI assets: served from root
- API endpoints: under /api
- Documentation: under /docs

### 5. Future Extensibility
Easy to add:
- SSL certificates
- Rate limiting
- Request logging
- Static asset caching
- Additional microservices

## Verification Steps

To verify the deployment works correctly:

1. **Start services:**
   ```bash
   docker-compose up --build
   ```

2. **Check all containers are healthy:**
   ```bash
   docker-compose ps
   ```
   All services should show "Up (healthy)" status.

3. **Access the application:**
   - Frontend: http://localhost:8080
   - API Docs: http://localhost:8080/docs
   - Health Check: http://localhost:8080/api/auth/health

4. **Test API routing:**
   ```bash
   curl http://localhost:8080/api/auth/health
   ```
   Should return: `{"status":"healthy"}`

5. **View logs:**
   ```bash
   docker-compose logs nginx
   docker-compose logs backend
   docker-compose logs frontend
   ```

## Container Dependencies

The startup order is managed by Docker Compose:

1. **db** - PostgreSQL starts first
2. **backend** - Waits for db to be healthy
3. **frontend** - Waits for backend to start
4. **nginx** - Waits for backend to be healthy and frontend to start

Health checks ensure each service is fully operational before dependent services start.

## Network Configuration

All services are on the same Docker network (default):
- Services communicate using service names as hostnames
- No need for localhost or 127.0.0.1 in inter-service communication
- External access only through nginx on port 8080

## Environment Variables

### Backend
- `DATABASE_URL`: PostgreSQL connection string
- `AUTH0_DOMAIN`: Auth0 tenant domain
- `AUTH0_API_AUDIENCE`: Auth0 API identifier
- `AUTH0_ALGORITHMS`: RS256 (default)
- `CORS_ORIGINS`: "*" (all requests via proxy)

### Frontend
- `VITE_AUTH0_DOMAIN`: Auth0 tenant domain
- `VITE_AUTH0_CLIENT_ID`: Auth0 application client ID
- `VITE_AUTH0_AUDIENCE`: Auth0 API identifier
- `VITE_API_URL`: `/api` (relative path through proxy)

## Security Considerations

### Current Setup (Development)
- HTTP only (no SSL)
- CORS set to "*" (acceptable because of proxy)
- No rate limiting
- No request size limits

### Production Recommendations
1. Enable HTTPS with valid certificates
2. Configure specific CORS origins
3. Add rate limiting in nginx
4. Set request size limits
5. Enable nginx access logs
6. Add security headers (HSTS, CSP, etc.)
7. Use secrets management for Auth0 credentials
8. Enable database SSL connections

## Troubleshooting

### Nginx Won't Start
**Symptoms:** nginx container exits immediately

**Solutions:**
- Check nginx.conf syntax: `docker run --rm -v $(pwd)/nginx/nginx.conf:/etc/nginx/nginx.conf nginx nginx -t`
- View logs: `docker-compose logs nginx`

### Backend Not Accessible
**Symptoms:** 502 Bad Gateway errors

**Solutions:**
- Verify backend is healthy: `docker-compose ps backend`
- Check backend logs: `docker-compose logs backend`
- Test direct backend access: `docker-compose exec nginx wget -O- http://backend:8000/`

### Frontend Not Loading
**Symptoms:** White screen or 502 errors

**Solutions:**
- Verify frontend is running: `docker-compose ps frontend`
- Check frontend logs: `docker-compose logs frontend`
- Test direct frontend access: `docker-compose exec nginx wget -O- http://frontend:5173/`

### Port 8080 Already in Use
**Symptoms:** Cannot start nginx container

**Solutions:**
- Find process using port: `lsof -i :8080` or `netstat -tunlp | grep 8080`
- Kill the process or change nginx port in docker-compose.yml

## Monitoring

### Health Check Endpoints

All services have health checks:

1. **Database:**
   ```bash
   docker-compose exec db pg_isready -U postgres
   ```

2. **Backend:**
   ```bash
   curl http://localhost:8080/api/auth/health
   ```

3. **Nginx:**
   ```bash
   curl -I http://localhost:8080/
   ```

### Log Monitoring

View real-time logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f nginx
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
```

## Performance Tuning

### Nginx
- Worker processes: Auto-configured based on CPU cores
- Worker connections: 1024 (suitable for moderate traffic)
- Proxy buffering: Enabled (default)

### Backend
- Uvicorn workers: 1 (development) - increase for production
- Database connection pool: SQLAlchemy default settings
- Async support: Enabled for I/O-bound operations

### Frontend
- Vite HMR: Enabled for development
- Production build: Use `npm run build` and serve static files

## Future Improvements

1. **Docker Compose Profiles:**
   - Development profile with volume mounts
   - Production profile with built images

2. **Multi-Stage Builds:**
   - Smaller production images
   - Faster deployment

3. **Health Check Improvements:**
   - Database connectivity checks in backend
   - Auth0 connectivity checks
   - Detailed health status endpoints

4. **Logging:**
   - Structured logging (JSON)
   - Log aggregation (ELK stack)
   - Distributed tracing

5. **Monitoring:**
   - Prometheus metrics
   - Grafana dashboards
   - Alerting rules

## Rollback Procedure

If issues occur with the nginx setup:

1. **Quick rollback** - Expose services directly:
   ```yaml
   # In docker-compose.yml, add to frontend service:
   ports:
     - "5173:5173"

   # Update Auth0 callback URLs back to port 5173
   ```

2. **Frontend environment** - Update .env:
   ```env
   VITE_API_URL=http://localhost:8000
   ```

3. **Restart:**
   ```bash
   docker-compose down
   docker-compose up --build
   ```

## Conclusion

The nginx reverse proxy solution addresses the runtime tunnel connectivity issues while providing a production-ready architecture that offers improved security, performance, and maintainability. The unified port 8080 entry point simplifies deployment and tunnel configuration.
