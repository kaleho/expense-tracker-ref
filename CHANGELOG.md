# Changelog

## [1.1.0] - 2024-12-26

### Fixed
- **Runtime tunnel connectivity issues** - Added nginx reverse proxy to provide unified access on port 8080
- **Container health checks** - Added health checks for backend and nginx services
- **CORS configuration** - Simplified CORS settings now that all traffic flows through proxy

### Added
- **Nginx Reverse Proxy Service**
  - New `nginx/` directory with Dockerfile and configuration
  - Routes traffic to frontend (/) and backend (/api)
  - Serves API documentation at /docs
  - Health check endpoint
  - Single port exposure (8080) for all services

- **Documentation**
  - `DEPLOYMENT_NOTES.md` - Comprehensive deployment and troubleshooting guide
  - `CHANGELOG.md` - This file
  - Updated `ARCHITECTURE.md` with nginx proxy details
  - Updated `README.md` with new port information
  - Updated `API_REFERENCE.md` with new base URLs

### Changed

#### Infrastructure
- **docker-compose.yml**
  - Added nginx service with health checks
  - Removed direct port exposure for backend and frontend (internal only)
  - Updated backend CORS_ORIGINS to "*" (safe with proxy)
  - Added backend health check using curl
  - Updated service dependencies to ensure proper startup order

#### Backend
- **Dockerfile**
  - Added curl package for health checks

#### Frontend
- **Environment Configuration**
  - Changed VITE_API_URL from `http://localhost:8000` to `/api` (relative path)
  - Updated all documentation to reference port 8080

#### Documentation
- **README.md**
  - Updated Auth0 callback URLs to use port 8080
  - Updated access instructions
  - Revised troubleshooting section
  - Updated service port information

- **ARCHITECTURE.md**
  - Added nginx to architecture diagram
  - Added "Nginx Reverse Proxy" section
  - Updated technology stack
  - Updated file structure

- **API_REFERENCE.md**
  - Changed base URL to `http://localhost:8080/api`
  - Added note about nginx proxy

- **.env.example**
  - Removed VITE_API_URL (now handled by proxy)

- **start.sh**
  - Added information about port 8080 access

### Technical Details

#### Nginx Configuration
- Listens on port 8080
- Proxy rules:
  - `/` → frontend:5173 (React app)
  - `/api/*` → backend:8000 (FastAPI)
  - `/docs` → backend:8000 (API docs)
  - `/openapi.json` → backend:8000 (OpenAPI schema)
- WebSocket support enabled
- Proper header forwarding for real IP and forwarded addresses

#### Health Checks
- **Database**: `pg_isready -U postgres`
- **Backend**: `curl -f http://localhost:8000/`
- **Nginx**: `wget --quiet --tries=1 --spider http://localhost:8080/`

#### Service Startup Order
1. Database starts and becomes healthy
2. Backend starts after DB is healthy
3. Frontend starts after backend
4. Nginx starts after backend is healthy

### Benefits

1. **Single Entry Point** - All services accessible through port 8080
2. **Simplified CORS** - All requests from same origin
3. **Production-Ready** - Architecture mirrors production deployments
4. **Easier Tunnel Configuration** - Single port to expose
5. **Path-Based Routing** - Clear separation between frontend and API
6. **Better Security** - Backend and frontend not directly exposed

### Migration Guide

For users updating from v1.0.0:

1. **Update Auth0 Configuration**
   - Change callback URLs from `http://localhost:5173` to `http://localhost:8080`
   - Change logout URLs from `http://localhost:5173` to `http://localhost:8080`
   - Change web origins from `http://localhost:5173` to `http://localhost:8080`

2. **Update Environment Variables**
   - Remove `VITE_API_URL` from `.env` (no longer needed)

3. **Rebuild Containers**
   ```bash
   docker-compose down
   docker-compose up --build
   ```

4. **Access Application**
   - New URL: http://localhost:8080 (instead of http://localhost:5173)
   - API Docs: http://localhost:8080/docs (instead of http://localhost:8000/docs)

### Breaking Changes

- **Port Change**: Application now runs on port 8080 instead of 5173
- **Auth0 URLs**: Must update callback and logout URLs in Auth0 dashboard
- **API Base URL**: Frontend now uses `/api` prefix instead of full URL

### Backward Compatibility

No backward compatibility with v1.0.0 due to architectural changes. All users must migrate to the new nginx-based setup.

### Known Issues

None

### Deprecations

- Direct access to backend on port 8000 (not exposed externally anymore)
- Direct access to frontend on port 5173 (not exposed externally anymore)

### Security Notes

- CORS is now set to "*" which is safe because all traffic flows through nginx proxy
- In production, implement additional nginx security features:
  - SSL/TLS termination
  - Rate limiting
  - Request size limits
  - Security headers (HSTS, CSP, X-Frame-Options)

### Performance Notes

- Nginx adds minimal latency (typically <1ms for proxying)
- Static asset serving can be optimized with nginx caching in production
- Health checks run every 10 seconds with minimal resource impact

### Testing

To verify the installation:

```bash
# Start services
docker-compose up --build

# Check all services are healthy
docker-compose ps

# Test frontend access
curl -I http://localhost:8080/

# Test backend health
curl http://localhost:8080/api/auth/health

# Test API docs
curl -I http://localhost:8080/docs
```

Expected results:
- All services show "Up (healthy)" status
- Frontend returns 200 OK
- Backend health returns `{"status":"healthy"}`
- API docs returns 200 OK

### Contributors

- Expense Tracker Development Team

### References

- [Nginx Documentation](https://nginx.org/en/docs/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Vite Proxy Configuration](https://vitejs.dev/config/server-options.html#server-proxy)
