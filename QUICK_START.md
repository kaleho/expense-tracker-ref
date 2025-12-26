# Quick Start Guide

Get the Expense Tracker up and running in 5 minutes!

## Prerequisites
- Docker and Docker Compose installed
- Auth0 account (free tier works)

## Step 1: Get Auth0 Credentials

1. Go to [auth0.com](https://auth0.com) and create a free account
2. Create an API:
   - Name: `Expense Tracker API`
   - Identifier: `https://expense-tracker-api`
3. Create a Single Page Application:
   - Name: `Expense Tracker`
   - Callback URLs: `http://localhost:8080`
   - Logout URLs: `http://localhost:8080`
   - Web Origins: `http://localhost:8080`
4. Note down:
   - Domain (e.g., `your-tenant.auth0.com`)
   - Client ID
   - API Audience (the identifier from step 2)

## Step 2: Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your Auth0 credentials
nano .env  # or use your favorite editor
```

Update these values in `.env`:
```env
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_API_AUDIENCE=https://expense-tracker-api

VITE_AUTH0_DOMAIN=your-tenant.auth0.com
VITE_AUTH0_CLIENT_ID=your-client-id-from-step-1
VITE_AUTH0_AUDIENCE=https://expense-tracker-api
```

## Step 3: Start the Application

```bash
docker-compose up --build
```

Wait for all services to start (about 1-2 minutes on first run).

## Step 4: Access the Application

Open your browser and go to:
- **Application**: http://localhost:8080
- **API Docs**: http://localhost:8080/docs

## Step 5: Sign In

1. Click "Sign In / Sign Up" on the landing page
2. Create an account or sign in with Auth0
3. You'll be redirected to the dashboard
4. Start adding expenses!

## Verify Installation

All containers should be running and healthy:
```bash
docker-compose ps
```

Test the health endpoint:
```bash
curl http://localhost:8080/api/auth/health
# Should return: {"status":"healthy"}
```

## Stopping the Application

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (deletes all data)
docker-compose down -v
```

## Troubleshooting

### Services won't start
```bash
# View logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs nginx
docker-compose logs db
```

### Port 8080 already in use
```bash
# Find what's using the port
lsof -i :8080  # macOS/Linux
netstat -ano | findstr :8080  # Windows

# Kill the process or change the port in docker-compose.yml
```

### Auth0 authentication fails
- Verify callback URLs in Auth0 match exactly: `http://localhost:8080`
- Check that domain doesn't include `https://` in `.env`
- Ensure API audience matches between backend and frontend config

### Database connection errors
```bash
# Restart just the database
docker-compose restart db

# Check database logs
docker-compose logs db
```

## Next Steps

- Read [README.md](README.md) for detailed features and usage
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- Review [API_REFERENCE.md](API_REFERENCE.md) for API documentation
- See [SETUP.md](SETUP.md) for development setup

## Default Categories

On first login, these categories are automatically created:
- Food
- Transport
- Entertainment
- Bills
- Shopping
- Other

You can add custom categories from the dashboard!

## Features to Explore

1. **Add Expense**: Click the "Add Expense" button
2. **View Analytics**: Check the "Overview" tab for charts
3. **Set Budget**: Go to "Budget" tab and set monthly limits
4. **Filter Expenses**: Use search and category filters in "Expenses" tab
5. **Recurring Expenses**: Mark expenses as recurring for automatic generation
6. **Dark Mode**: Toggle with the moon/sun icon in the header

## Support

For issues or questions:
- Check [DEPLOYMENT_NOTES.md](DEPLOYMENT_NOTES.md) for detailed troubleshooting
- Review application logs: `docker-compose logs -f`
- File an issue on the project repository

## Quick Commands Reference

```bash
# Start in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Restart a service
docker-compose restart [service-name]

# Rebuild a specific service
docker-compose up --build [service-name]

# Stop everything
docker-compose down

# Clean everything (including volumes)
docker-compose down -v

# Check service status
docker-compose ps

# Execute command in container
docker-compose exec backend bash
docker-compose exec frontend sh
```

Enjoy tracking your expenses! 🎉
