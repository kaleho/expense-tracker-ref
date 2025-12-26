# Personal Expense Tracker

A full-stack expense tracking application with authentication, budget management, and analytics.

## Features

### Core Features
- **Expense Management**: Add, edit, and delete expenses with amount, description, category, and date
- **Categories**: Predefined categories (Food, Transport, Entertainment, Bills, Shopping, Other) + custom categories
- **Monthly Overview**: Total spent + breakdown by category with bar and pie charts
- **Filtering & Search**: Filter by month, category, or search by description
- **Budget Tracking**: Set monthly budgets and track spending progress
- **Recurring Expenses**: Mark expenses as monthly recurring for automatic generation

### Additional Features
- **Dark Mode**: Full dark mode support with system preference detection
- **Auth0 Integration**: Secure authentication with automatic user provisioning
- **Responsive Design**: Works on desktop and mobile devices
- **Real-time Updates**: Instant feedback on all operations

## Tech Stack

### Frontend
- **React** with TypeScript
- **Vite** for fast development
- **shadcn/ui** component library
- **Tailwind CSS** for styling
- **Recharts** for data visualization
- **Auth0 React SDK** for authentication

### Backend
- **FastAPI** (Python)
- **SQLAlchemy** ORM
- **PostgreSQL** database
- **Auth0** JWT validation
- **Pydantic** for data validation

## Prerequisites

- Docker and Docker Compose
- Auth0 account (free tier works)

## Auth0 Setup

1. Create a free Auth0 account at [auth0.com](https://auth0.com)

2. Create an **API** in Auth0:
   - Go to Applications → APIs → Create API
   - Name: `Expense Tracker API`
   - Identifier: `https://expense-tracker-api` (or your preferred identifier)
   - Signing Algorithm: RS256

3. Create an **Application** in Auth0:
   - Go to Applications → Applications → Create Application
   - Name: `Expense Tracker`
   - Type: Single Page Application
   - In Settings:
     - Allowed Callback URLs: `http://localhost:8080`
     - Allowed Logout URLs: `http://localhost:8080`
     - Allowed Web Origins: `http://localhost:8080`
     - Save Changes

4. Note down these values:
   - Domain (from Application settings)
   - Client ID (from Application settings)
   - API Audience (the identifier from step 2)

## Installation & Setup

1. **Clone the repository** (or use the existing directory)

2. **Create environment file**:
   ```bash
   cp .env.example .env
   ```

3. **Update `.env` with your Auth0 credentials**:
   ```env
   AUTH0_DOMAIN=your-tenant.auth0.com
   AUTH0_API_AUDIENCE=https://expense-tracker-api

   VITE_AUTH0_DOMAIN=your-tenant.auth0.com
   VITE_AUTH0_CLIENT_ID=your-client-id-here
   VITE_AUTH0_AUDIENCE=https://expense-tracker-api
   ```

4. **Start the application**:
   ```bash
   docker-compose up --build
   ```

   This will start:
   - PostgreSQL database (internal)
   - FastAPI backend (internal)
   - React frontend (internal)
   - Nginx reverse proxy on port 8080

5. **Access the application**:
   - Application: http://localhost:8080
   - Backend API docs: http://localhost:8080/docs

6. **Verify deployment** (optional):
   ```bash
   ./test-deployment.sh
   ```

## Usage

### First Time Login
1. Click "Sign In / Sign Up" on the landing page
2. Create an account or login with Auth0
3. You'll be automatically redirected to the dashboard
4. Default categories will be created for you automatically

### Adding Expenses
1. Click "Add Expense" button
2. Fill in amount, description, category, and date
3. Optionally mark as recurring and set the day of month
4. Click "Add Expense"

### Managing Budget
1. Go to the "Budget" tab
2. Set your monthly budget amount
3. The overview will show your spending vs budget

### Viewing Analytics
1. Go to the "Overview" tab
2. Select a month using the date picker
3. View total spent, budget remaining, and category breakdown
4. See bar chart and pie chart visualizations

### Generating Recurring Expenses
1. Click "Generate Recurring" button
2. All recurring expenses will be created for the current month
3. This can be run manually or set up as a cron job

### Filtering Expenses
1. Go to the "Expenses" tab
2. Use the search box to find expenses by description
3. Use the category dropdown to filter by category
4. Results update in real-time

### Dark Mode
- Click the moon/sun icon in the header to toggle dark mode
- Your preference is saved automatically

## API Documentation

Once the backend is running, visit http://localhost:8080/docs for interactive API documentation.

### Key Endpoints

All API endpoints are prefixed with `/api`.

#### Authentication
- `GET /api/auth/me` - Get current user (auto-provisions on first login)
- `GET /api/auth/health` - Health check

#### Expenses
- `GET /api/expenses` - List expenses (with optional filters)
- `POST /api/expenses` - Create expense
- `GET /api/expenses/{id}` - Get expense details
- `PUT /api/expenses/{id}` - Update expense
- `DELETE /api/expenses/{id}` - Delete expense
- `POST /api/expenses/generate-recurring` - Generate recurring expenses

#### Categories
- `GET /api/categories` - List categories
- `POST /api/categories` - Create custom category
- `DELETE /api/categories/{id}` - Delete custom category

#### Budgets
- `GET /api/budgets` - List all budgets
- `GET /api/budgets/{month}` - Get budget for specific month
- `POST /api/budgets` - Create budget
- `PUT /api/budgets/{month}` - Update budget
- `DELETE /api/budgets/{month}` - Delete budget

#### Analytics
- `GET /api/analytics/monthly/{month}` - Get monthly overview with breakdown

## Development

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development
```bash
cd frontend
npm install
npm run dev
```

### Database Migrations
The application uses SQLAlchemy and creates tables automatically on startup. For production, consider using Alembic for migrations.

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── core/          # Configuration, auth, database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── routers/       # API endpoints
│   │   └── main.py        # FastAPI application
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   │   └── ui/        # shadcn/ui components
│   │   ├── pages/         # Page components
│   │   ├── lib/           # Utilities
│   │   └── types/         # TypeScript types
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Docker Deployment

The application uses docker-compose with the following services:

- **db**: PostgreSQL 16 database
- **backend**: FastAPI application (port 8000 internal)
- **frontend**: Vite dev server (port 5173 internal)
- **workspace**: Nginx reverse proxy (port 8080 exposed)

### Service Health Checks

All services have health checks configured:
- Database: `pg_isready` check
- Backend: HTTP check on `/` endpoint
- Frontend: HTTP check on dev server
- Workspace: HTTP check on nginx

### Container Naming

The nginx service is named "workspace" to align with workflow expectations. When started by the workflow system with `WORKFLOW_ID`, the container will be named `${WORKFLOW_ID}-workspace`.

## Quick Verification

After starting the application, run the comprehensive test suite:

```bash
./test-deployment.sh
```

This will verify:
- ✅ All containers are healthy
- ✅ All endpoints are accessible
- ✅ Database connectivity works
- ✅ Configuration is valid

For detailed health checks:
```bash
./health-check.sh
```

## Additional Documentation

- **[DEPLOYMENT_SUCCESS.md](DEPLOYMENT_SUCCESS.md)** - Complete deployment guide with troubleshooting
- **[RUNTIME_FIXES_FINAL.md](RUNTIME_FIXES_FINAL.md)** - Technical details of runtime optimizations
- **[API_REFERENCE.md](API_REFERENCE.md)** - Complete API documentation
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture overview

## Troubleshooting

### Auth0 Issues
- Ensure all URLs in Auth0 settings match exactly (including http/https)
- Check that the API audience matches in both backend and frontend configs
- Verify the Auth0 domain doesn't include "https://"

### Database Connection Issues
- Make sure PostgreSQL container is healthy: `docker-compose ps`
- Check database logs: `docker-compose logs db`
- Verify DATABASE_URL in backend/.env

### CORS Issues
- Backend CORS_ORIGINS must include frontend URL
- Check browser console for specific CORS errors

### Port Already in Use
- Stop any existing services on port 8080
- Or change the nginx port mapping in docker-compose.yml

### Container Health Issues
- Check all containers are running: `docker-compose ps`
- View logs: `docker-compose logs [service-name]`
- Restart services: `docker-compose restart`

### Vite HMR (Hot Module Replacement) Not Working
- HMR is configured to work through nginx proxy on port 8080
- WebSocket connections are proxied correctly in nginx configuration
- If HMR fails, check nginx logs: `docker-compose logs workspace`

### Tunnel/Infrastructure Warnings
When running in a workflow environment with tunneling (e.g., Cloudflare Tunnel), you may see these warnings:
- `failed to sufficiently increase receive buffer size` - This is a QUIC protocol optimization warning and can be safely ignored
- These warnings are from the tunnel infrastructure, not the application itself
- The application will function correctly despite these warnings
- To verify application health, check: `docker-compose ps` (all services should be "healthy")

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
