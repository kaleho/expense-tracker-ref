# Runtime Fixes Applied

This document summarizes the fixes applied to resolve the runtime issues with the Expense Tracker application.

## Issues Identified

1. **API Routing Mismatch**: The nginx reverse proxy was configured to forward `/api` requests to the backend, but the FastAPI routes were not prefixed with `/api`, causing 404 errors.

2. **WebSocket Connection Issues**: The tunnel container was unable to connect to port 8080, likely due to:
   - Missing WebSocket support for Vite HMR (Hot Module Replacement)
   - Incomplete proxy configuration for handling WebSocket upgrades

## Fixes Applied

### 1. Backend API Routing (backend/app/main.py)

**Problem**: API routes were mounted at the root level (`/expenses`, `/categories`, etc.) instead of under the `/api` prefix.

**Solution**: Added `/api` prefix to all router includes:

```python
# Before
app.include_router(auth_router)
app.include_router(expenses_router)
app.include_router(categories_router)
app.include_router(budgets_router)
app.include_router(analytics_router)

# After
app.include_router(auth_router, prefix="/api")
app.include_router(expenses_router, prefix="/api")
app.include_router(categories_router, prefix="/api")
app.include_router(budgets_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
```

This ensures all API endpoints are accessible at `/api/expenses`, `/api/categories`, etc., matching the nginx proxy configuration.

### 2. Nginx Configuration (nginx/nginx.conf)

**Problem**: Incomplete proxy headers and missing WebSocket timeout configuration.

**Solution**: Enhanced proxy configuration with:
- Extended `proxy_read_timeout` for long-lived WebSocket connections
- Proper header forwarding for both API and frontend proxies

```nginx
location /api/ {
    proxy_pass http://backend;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection 'upgrade';
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_cache_bypass $http_upgrade;
    proxy_read_timeout 86400;  # 24 hours for WebSocket connections
}

location / {
    proxy_pass http://frontend;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection 'upgrade';
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_cache_bypass $http_upgrade;
    proxy_read_timeout 86400;  # 24 hours for WebSocket connections
}
```

### 3. Vite Configuration (frontend/vite.config.ts)

**Problem**: Vite HMR (Hot Module Replacement) WebSocket connections were not properly configured for the Docker/nginx setup.

**Solution**: Added HMR configuration to handle WebSocket connections through the nginx reverse proxy:

```typescript
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    watch: {
      usePolling: true,  // Required for Docker volume watching
    },
    hmr: {
      host: 'localhost',
      clientPort: 8080,  // Use nginx port for HMR WebSocket
    },
  },
})
```

Key changes:
- `usePolling: true` - Enables file watching in Docker volumes
- `hmr.clientPort: 8080` - Directs HMR WebSocket to connect through nginx on port 8080
- `hmr.host: 'localhost'` - Ensures WebSocket connects to the correct host

### 4. Documentation Updates (README.md)

**Problem**: Documentation incorrectly listed API endpoints without the `/api` prefix and referenced port 8000 for API docs.

**Solution**: Updated all API endpoint documentation to include the `/api` prefix and corrected the docs URL to `http://localhost:8080/docs`.

## Technical Explanation

### Why These Fixes Work

1. **Unified API Path**: By prefixing all backend routes with `/api` in FastAPI, we ensure consistency with the nginx proxy configuration. Nginx forwards requests from `http://localhost:8080/api/*` to `http://backend:8000/api/*`, which now correctly matches the FastAPI routes.

2. **WebSocket Support**: The tunnel container needs to establish WebSocket connections for proper operation. The nginx configuration now properly handles WebSocket upgrade requests with:
   - `proxy_http_version 1.1` - Required for WebSocket
   - `Upgrade` and `Connection` headers - Enable WebSocket handshake
   - `proxy_read_timeout 86400` - Prevents timeout on long-lived connections

3. **HMR Configuration**: Vite's development server uses WebSocket for Hot Module Replacement. By configuring `hmr.clientPort: 8080`, the browser connects to the HMR WebSocket through nginx (on port 8080) instead of trying to connect directly to the frontend container (port 5173), which is not exposed.

4. **File Watching in Docker**: The `usePolling: true` option enables Vite to detect file changes in Docker volumes, which don't trigger native filesystem events.

## Verification

After applying these fixes, the application should:

1. ✅ Serve the frontend at `http://localhost:8080`
2. ✅ Handle API requests at `http://localhost:8080/api/*`
3. ✅ Provide API documentation at `http://localhost:8080/docs`
4. ✅ Support Vite HMR through WebSocket connections
5. ✅ Allow the tunnel container to connect successfully on port 8080

## Testing

To verify the fixes:

```bash
# Start the application
docker-compose up --build

# Test the frontend
curl http://localhost:8080

# Test the API health endpoint
curl http://localhost:8080/api/auth/health

# Test the API docs
curl http://localhost:8080/docs

# Verify WebSocket support (should show "Upgrade: websocket" in response)
curl -i -N -H "Connection: Upgrade" -H "Upgrade: websocket" http://localhost:8080
```

## Additional Notes

- The application uses nginx as a reverse proxy to route requests to the appropriate service (frontend or backend)
- All inter-service communication happens on the internal Docker network
- Only port 8080 is exposed to the host, providing a single entry point for the application
- WebSocket connections are essential for both Vite HMR and the tunnel container functionality
