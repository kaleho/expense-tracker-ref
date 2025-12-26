# Quick Reference Card

## One-Line Commands

```bash
# Start everything
./start.sh

# Run all tests
./test-deployment.sh

# Check health
./health-check.sh

# View logs
docker-compose logs -f

# Stop everything
docker-compose down

# Restart a service
docker-compose restart backend
```

## Access Points

| What | URL |
|------|-----|
| **Frontend** | http://localhost:8080 |
| **API Docs** | http://localhost:8080/docs |
| **Health Check** | http://localhost:8080/api/auth/health |

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Service unhealthy | `docker-compose restart <service>` |
| Can't connect | Check `docker-compose ps` all healthy |
| Auth fails | Update .env with real Auth0 credentials |
| HMR not working | Check `docker-compose logs workspace` |
| Port 8080 in use | `docker-compose down` first |

## Service Names

- `db` - PostgreSQL database
- `backend` - FastAPI server
- `frontend` - Vite dev server
- `workspace` - Nginx proxy

## Container Names (in workflow)

- `${WORKFLOW_ID}-db`
- `${WORKFLOW_ID}-backend`
- `${WORKFLOW_ID}-frontend`
- `${WORKFLOW_ID}-workspace`

## Health Check Locations

- Database: `pg_isready -U postgres`
- Backend: `http://localhost:8000/api/auth/health`
- Frontend: `http://localhost:5173/`
- Workspace: `http://localhost:8080/`

## Configuration Files

| File | Purpose |
|------|---------|
| `.env` | Environment variables (Auth0 config) |
| `docker-compose.yml` | Container orchestration |
| `nginx/nginx.conf` | Reverse proxy config |
| `frontend/vite.config.ts` | Frontend dev server config |

## Tunnel Warnings (Safe to Ignore)

```
failed to sufficiently increase receive buffer size
```

This is from Cloudflare Tunnel infrastructure, not your app. ✅ Safe to ignore.

## Test Checklist

- [ ] All containers healthy: `docker-compose ps`
- [ ] Frontend loads: http://localhost:8080
- [ ] API responds: http://localhost:8080/api/auth/health
- [ ] Docs load: http://localhost:8080/docs
- [ ] Can login (after Auth0 config)
- [ ] Can add expense
- [ ] Can edit expense
- [ ] Can delete expense
- [ ] Dark mode works
- [ ] Charts display

## Emergency Commands

```bash
# Nuclear option - rebuild everything
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d

# Check what's using port 8080
sudo lsof -i :8080

# Kill all containers
docker-compose down --remove-orphans

# View container resource usage
docker stats

# Get a shell in a container
docker-compose exec backend bash
docker-compose exec frontend sh
```

## Documentation Index

- **README.md** - Main setup guide
- **DEPLOYMENT_SUCCESS.md** - Complete deployment guide ⭐
- **RUNTIME_FIXES_FINAL.md** - Technical fix details
- **CHANGES_SUMMARY.md** - Summary of all changes
- **API_REFERENCE.md** - API documentation
- **ARCHITECTURE.md** - System architecture
- **QUICK_START.md** - Quick start guide

## Environment Variables Required

```env
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_API_AUDIENCE=https://expense-tracker-api
VITE_AUTH0_DOMAIN=your-tenant.auth0.com
VITE_AUTH0_CLIENT_ID=your-client-id-here
VITE_AUTH0_AUDIENCE=https://expense-tracker-api
```

## Success Indicators

✅ `docker-compose ps` shows all "healthy"
✅ http://localhost:8080 loads
✅ http://localhost:8080/api/auth/health returns 200
✅ No errors in `docker-compose logs`

## Getting Help

1. Check logs: `docker-compose logs <service>`
2. Run tests: `./test-deployment.sh`
3. Check health: `./health-check.sh`
4. Read: DEPLOYMENT_SUCCESS.md

## Common Workflows

### First Time Setup
```bash
cp .env.example .env
# Edit .env with Auth0 credentials
./start.sh
./test-deployment.sh
```

### Daily Development
```bash
docker-compose up -d
# Make changes to code
# HMR auto-updates frontend
docker-compose logs -f
```

### After Code Changes
```bash
docker-compose restart backend  # For backend changes
# Frontend auto-reloads via HMR
```

### Debugging Issues
```bash
docker-compose ps              # Check status
docker-compose logs backend    # Check backend logs
docker-compose logs workspace  # Check proxy logs
./test-deployment.sh          # Run all tests
```

### Clean Restart
```bash
docker-compose down
docker-compose up --build -d
./health-check.sh
```
