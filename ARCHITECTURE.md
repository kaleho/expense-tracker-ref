# Architecture Overview

This document describes the architecture and design decisions for the Expense Tracker application.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      User Browser                        │
│                  http://localhost:8080                   │
└───────────────────────┬─────────────────────────────────┘
                        │
                        │ Auth0 Authentication
                        ↓
         ┌──────────────────────────────┐
         │     Auth0 (SaaS)             │
         │  - User Authentication        │
         │  - JWT Token Generation       │
         └──────────────┬───────────────┘
                        │
                        ↓
         ┌──────────────────────────────┐
         │   Nginx Reverse Proxy        │
         │   Port: 8080                 │
         │  - Routes / to Frontend       │
         │  - Routes /api to Backend     │
         │  - Routes /docs to Backend    │
         └──────────────┬───────────────┘
                        │
              ┌─────────┴─────────┐
              │                   │
              ↓                   ↓
┌──────────────────────┐ ┌──────────────────────┐
│ React Frontend       │ │ FastAPI Backend      │
│ (Internal: 5173)     │ │ (Internal: 8000)     │
│ - shadcn/ui          │ │ - Auth0 JWT          │
│ - Tailwind CSS       │ │ - Business Logic     │
│ - Recharts           │ │ - SQLAlchemy ORM     │
│ - Dark Mode          │ │                      │
└──────────────────────┘ └───────────┬──────────┘
                                     │
                                     │ SQLAlchemy
                                     ↓
                     ┌──────────────────────────────┐
                     │   PostgreSQL Database        │
                     │   (Internal: 5432)           │
                     │  - User Data                 │
                     │  - Expenses & Categories      │
                     │  - Budgets                   │
                     └──────────────────────────────┘
```

## Technology Stack

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **shadcn/ui** - Component library built on Radix UI
- **Tailwind CSS** - Utility-first CSS framework
- **Recharts** - Data visualization library
- **Auth0 React SDK** - Authentication
- **Axios** - HTTP client
- **date-fns** - Date manipulation

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database operations
- **PostgreSQL** - Relational database
- **Pydantic** - Data validation
- **python-jose** - JWT handling
- **httpx** - Async HTTP client for Auth0 JWKS
- **Uvicorn** - ASGI server

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Nginx** - Reverse proxy
- **PostgreSQL 16** - Database server

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    auth0_id VARCHAR PRIMARY KEY,  -- Auth0 subject claim
    email VARCHAR UNIQUE NOT NULL,
    name VARCHAR,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Categories Table
```sql
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    user_id VARCHAR REFERENCES users(auth0_id),
    is_default BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Expenses Table
```sql
CREATE TABLE expenses (
    id SERIAL PRIMARY KEY,
    amount FLOAT NOT NULL,
    description VARCHAR NOT NULL,
    date DATE NOT NULL,
    user_id VARCHAR REFERENCES users(auth0_id),
    category_id INTEGER REFERENCES categories(id),
    is_recurring BOOLEAN DEFAULT FALSE,
    recurrence_day INTEGER,  -- Day of month (1-31)
    last_generated DATE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Budgets Table
```sql
CREATE TABLE budgets (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR REFERENCES users(auth0_id),
    month VARCHAR NOT NULL,  -- Format: YYYY-MM
    amount FLOAT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, month)
);
```

## Authentication Flow

### 1. Initial Login
```
User → Click "Sign In"
     → Redirect to Auth0 Hosted Login
     → User enters credentials
     → Auth0 validates & creates session
     → Redirect to app with authorization code
     → Exchange code for JWT access token
     → Store token in memory (Auth0 React SDK)
```

### 2. API Request Authentication
```
Frontend → Get token from Auth0 SDK
        → Add to Authorization header
        → Send request to backend

Backend → Extract JWT from header
       → Fetch JWKS from Auth0
       → Validate JWT signature
       → Verify audience & issuer
       → Extract user ID from 'sub' claim
       → Process request with user context
```

### 3. User Auto-Provisioning
```
First API call → GET /auth/me
              → Backend checks if user exists in DB
              → If not, create user record
              → Create default categories
              → Return user info
```

## Nginx Reverse Proxy

The application uses Nginx as a reverse proxy to provide a unified entry point on port 8080. This design choice offers several benefits:

### Benefits
1. **Single Port Access**: Users access everything through http://localhost:8080
2. **API Path Consistency**: Frontend can use relative paths (`/api`) for backend calls
3. **Simplified CORS**: All requests appear to come from the same origin
4. **Production Ready**: Same architecture works in production with minimal changes
5. **SSL Termination**: Easy to add HTTPS at the proxy level in production

### Routing Rules
```nginx
/              → Frontend (React app)
/api/*         → Backend (FastAPI)
/docs          → Backend (API documentation)
/openapi.json  → Backend (OpenAPI schema)
```

### Configuration
The nginx configuration (`nginx/nginx.conf`) handles:
- HTTP/1.1 with WebSocket upgrade support
- Proper header forwarding (Host, X-Real-IP, X-Forwarded-For)
- MIME type handling for static assets
- Proxy buffering and caching

## Key Design Decisions

### 1. Auth0 for Authentication
**Why:**
- Industry-standard security
- No need to manage passwords
- Built-in MFA support
- Free tier sufficient for most use cases

**Alternative considered:** Roll our own JWT auth
**Rejected because:** Security is hard; Auth0 is battle-tested

### 2. PostgreSQL Database
**Why:**
- ACID compliance
- Relational data fits the domain well
- Excellent JSON support for future extensions
- Robust and mature

**Alternative considered:** MongoDB
**Rejected because:** Relations between users, expenses, and categories are well-defined

### 3. FastAPI Backend
**Why:**
- Automatic OpenAPI documentation
- Native async support
- Excellent performance
- Type hints with Pydantic
- Easy to learn and maintain

**Alternative considered:** Express.js (Node)
**Rejected because:** Python has better data science ecosystem for future analytics

### 4. shadcn/ui Components
**Why:**
- Copy-paste components (not a dependency)
- Built on Radix UI (accessible)
- Full customization control
- Tailwind-based styling

**Alternative considered:** Material-UI
**Rejected because:** Heavier bundle size, harder to customize

### 5. Recharts for Analytics
**Why:**
- React-native
- Composable chart components
- Good balance of features vs size
- MIT license

**Alternative considered:** Chart.js
**Rejected because:** Recharts is more React-friendly

## Data Flow Examples

### Adding an Expense
```
1. User clicks "Add Expense" → Opens dialog (ExpenseForm.tsx)
2. User fills form and submits
3. Frontend validates data
4. POST /expenses with JWT token
5. Backend validates JWT
6. Backend validates expense data (Pydantic)
7. Backend creates expense in DB
8. Backend returns created expense
9. Frontend updates local state
10. Frontend refetches overview data
11. UI updates with new expense and updated charts
```

### Monthly Overview
```
1. User selects month → Updates state in Dashboard
2. Frontend calls GET /analytics/monthly/{month}
3. Backend queries expenses for that month
4. Backend aggregates by category
5. Backend calculates percentages
6. Backend fetches budget (if exists)
7. Backend returns comprehensive overview
8. Frontend renders:
   - Summary cards (total, budget, remaining)
   - Bar chart (spending by category)
   - Pie chart (category distribution)
```

### Recurring Expenses
```
1. User marks expense as recurring
2. Backend stores is_recurring=true, recurrence_day=N
3. Later, user clicks "Generate Recurring"
4. Backend finds all recurring templates
5. For each template:
   - Check if already generated this month
   - Create new expense with current month date
   - Update last_generated timestamp
6. Return count of created expenses
7. Frontend refetches expense list
```

## Security Considerations

### 1. Authentication
- All endpoints (except health check) require valid JWT
- Tokens validated against Auth0 JWKS
- Signature, audience, and issuer verified
- Expired tokens rejected

### 2. Authorization
- User ID extracted from JWT 'sub' claim
- All queries filtered by user_id
- Users can only access their own data
- No admin/super-user role (all users equal)

### 3. Data Validation
- Pydantic models validate all input
- SQL injection prevented by ORM
- XSS prevented by React's default escaping
- CORS restricted to known origins

### 4. Secrets Management
- Auth0 credentials in environment variables
- .env file excluded from git
- Database password in environment
- No hardcoded secrets in code

## Performance Optimizations

### 1. Database Indexes
- Primary keys on all tables
- Index on expenses.date for date filtering
- Index on expenses.user_id for user queries
- Index on categories.user_id

### 2. Frontend
- React component memoization where appropriate
- Efficient re-renders with proper state management
- Code splitting at route level (potential)
- Lazy loading of charts

### 3. Backend
- Database connection pooling (SQLAlchemy)
- Async endpoints where beneficial
- JWKS caching to reduce Auth0 calls
- Efficient ORM queries with joins

## Scalability Considerations

### Current State (Single Server)
- Good for 100s of concurrent users
- Database on same host as app
- Stateless backend (horizontal scaling ready)

### Future Improvements
1. **Database Separation**
   - Managed PostgreSQL (AWS RDS, etc.)
   - Connection pooling with PgBouncer
   - Read replicas for analytics

2. **Caching Layer**
   - Redis for session storage
   - Cache monthly overviews
   - Cache category lists

3. **CDN for Frontend**
   - Cloudflare or similar
   - Edge caching of static assets
   - Global distribution

4. **Background Jobs**
   - Celery for recurring expense generation
   - Scheduled monthly report emails
   - Data analytics processing

5. **Monitoring**
   - Application metrics (Prometheus)
   - Error tracking (Sentry)
   - Log aggregation (ELK stack)

## Development Workflow

### Local Development
```bash
# Start all services
docker-compose up

# Backend only (for Python debugging)
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Frontend only (for faster HMR)
cd frontend
npm run dev
```

### Code Quality
- Python: Type hints + mypy
- TypeScript: Strict mode enabled
- ESLint for frontend
- Black/autopep8 for Python formatting
- Prettier for TypeScript/React

### Testing Strategy (Future)
- **Backend:**
  - pytest for unit tests
  - FastAPI TestClient for integration tests
  - Mock Auth0 JWT validation

- **Frontend:**
  - Vitest for unit tests
  - React Testing Library
  - Playwright for E2E tests

## Deployment Architecture (Production)

```
Internet
    │
    ↓
[Load Balancer]
    │
    ├→ [Frontend Container 1] ─┐
    ├→ [Frontend Container 2] ─┤→ [CDN/Static Assets]
    └→ [Frontend Container N] ─┘
    │
    ├→ [Backend Container 1] ─┐
    ├→ [Backend Container 2] ─┤→ [PostgreSQL Primary]
    └→ [Backend Container N] ─┘      │
                                     ↓
                              [PostgreSQL Replica]
```

## File Structure

```
/workspace
├── backend/
│   ├── app/
│   │   ├── core/          # Config, auth, database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── routers/       # API endpoints
│   │   └── main.py        # FastAPI app
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   │   └── ui/        # shadcn/ui components
│   │   ├── pages/         # Page components
│   │   ├── lib/           # Utilities
│   │   ├── types/         # TypeScript types
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── Dockerfile
│   └── .env
├── nginx/
│   ├── nginx.conf         # Nginx configuration
│   └── Dockerfile         # Nginx container
├── docker-compose.yml
├── .env.example
├── .gitignore
├── start.sh               # Quick start script
├── README.md
├── SETUP.md
├── API_REFERENCE.md
└── ARCHITECTURE.md (this file)
```

## Future Enhancements

### Short Term
1. Export expenses to CSV/PDF
2. Multi-currency support
3. Expense tags/labels
4. Custom date range filtering
5. Expense attachments (receipts)

### Medium Term
1. Spending trends over time
2. Budget alerts and notifications
3. Shared budgets (family accounts)
4. Mobile app (React Native)
5. Expense splitting with others

### Long Term
1. AI-powered expense categorization
2. Predictive budget recommendations
3. Bank account integration
4. Investment tracking
5. Financial goal planning

## Contributing

When contributing to this project:
1. Follow the existing code style
2. Write meaningful commit messages
3. Update documentation as needed
4. Add tests for new features
5. Ensure Docker build succeeds

## License

MIT License - See LICENSE file for details
