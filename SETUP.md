# Detailed Setup Guide

This guide will walk you through setting up the Expense Tracker application from scratch.

## Prerequisites

Before you begin, ensure you have:
- Docker Desktop installed and running
- A web browser
- 15 minutes of time

## Step 1: Auth0 Configuration

### 1.1 Create Auth0 Account
1. Go to https://auth0.com
2. Click "Sign Up" and create a free account
3. Choose a tenant domain (e.g., `my-expense-tracker`)
4. Complete the signup process

### 1.2 Create Auth0 API
1. In the Auth0 Dashboard, go to **Applications** → **APIs**
2. Click **Create API**
3. Fill in:
   - **Name**: `Expense Tracker API`
   - **Identifier**: `https://expense-tracker-api`
     (This is your API audience - can be any URL-like string)
   - **Signing Algorithm**: `RS256`
4. Click **Create**
5. **Save the Identifier** - you'll need it later

### 1.3 Create Auth0 Application
1. In the Auth0 Dashboard, go to **Applications** → **Applications**
2. Click **Create Application**
3. Fill in:
   - **Name**: `Expense Tracker Frontend`
   - **Application Type**: Select **Single Page Web Applications**
4. Click **Create**
5. Go to the **Settings** tab
6. Note down:
   - **Domain** (e.g., `dev-abc123.us.auth0.com`)
   - **Client ID** (long alphanumeric string)
7. Scroll down to **Application URIs** and set:
   - **Allowed Callback URLs**: `http://localhost:5173`
   - **Allowed Logout URLs**: `http://localhost:5173`
   - **Allowed Web Origins**: `http://localhost:5173`
8. Scroll down and click **Save Changes**

### 1.4 Configure API Permissions (Optional but Recommended)
1. In your Application settings, scroll to **APIs**
2. Find the **Expense Tracker API** and authorize it

## Step 2: Configure Environment Variables

### 2.1 Create .env file
In the project root directory:
```bash
cp .env.example .env
```

### 2.2 Edit .env file
Open `.env` in a text editor and replace the placeholder values:

```env
# Backend Auth0 Config
AUTH0_DOMAIN=your-tenant.us.auth0.com          # From Application Settings
AUTH0_API_AUDIENCE=https://expense-tracker-api  # From API Settings (Identifier)

# Frontend Auth0 Config
VITE_AUTH0_DOMAIN=your-tenant.us.auth0.com     # Same as above
VITE_AUTH0_CLIENT_ID=your_client_id_here       # From Application Settings
VITE_AUTH0_AUDIENCE=https://expense-tracker-api # Same as API Audience
VITE_API_URL=http://localhost:8000             # Keep as is for local development
```

**Important Notes:**
- Do NOT include `https://` in the domain values
- The API Audience must match exactly in all three places
- Keep the `VITE_API_URL` as `http://localhost:8000` for local development

### Example with Real Values:
```env
AUTH0_DOMAIN=dev-12345xyz.us.auth0.com
AUTH0_API_AUDIENCE=https://expense-tracker-api

VITE_AUTH0_DOMAIN=dev-12345xyz.us.auth0.com
VITE_AUTH0_CLIENT_ID=abcdef123456789ABCDEF
VITE_AUTH0_AUDIENCE=https://expense-tracker-api
VITE_API_URL=http://localhost:8000
```

## Step 3: Start the Application

### 3.1 Using the Start Script (Recommended)
```bash
./start.sh
```

This will:
- Check your .env configuration
- Start all Docker containers
- Set up the database
- Launch the application

### 3.2 Manual Start
```bash
docker-compose up --build
```

### 3.3 First Run
The first time you run the application:
- Docker will download necessary images (PostgreSQL, Node, Python)
- This may take 5-10 minutes depending on your internet speed
- Subsequent starts will be much faster (30-60 seconds)

### 3.4 Verify Services are Running
Wait for these messages in the logs:
```
✓ db         | database system is ready to accept connections
✓ backend    | Application startup complete
✓ frontend   | Local: http://localhost:5173/
```

## Step 4: Access the Application

1. Open your browser and go to: **http://localhost:5173**
2. You should see the Expense Tracker login page
3. Click **"Sign In / Sign Up"**
4. You'll be redirected to Auth0
5. Create a new account or login

### First Login
On your first successful login:
- You'll be redirected back to the application
- A user account will be automatically created in the database
- Default categories will be created for you (Food, Transport, Entertainment, Bills, Shopping, Other)
- You'll see the main dashboard

## Step 5: Verify Everything Works

### 5.1 Test Adding an Expense
1. Click **"Add Expense"** button
2. Fill in:
   - Amount: `50.00`
   - Description: `Groceries`
   - Category: `Food`
   - Date: Today's date
3. Click **"Add Expense"**
4. The expense should appear in the list

### 5.2 Test the Overview
1. Click the **"Overview"** tab
2. You should see:
   - Total spent: $50.00
   - A bar chart showing Food category
   - A pie chart showing 100% Food

### 5.3 Test Budget
1. Click the **"Budget"** tab
2. Set a budget: `1000.00`
3. Click **"Set Budget"**
4. Go back to Overview
5. You should see budget remaining: $950.00

### 5.4 Test Dark Mode
1. Click the moon/sun icon in the header
2. The theme should toggle between light and dark

### 5.5 Test Filtering
1. Add a few more expenses in different categories
2. Go to the **"Expenses"** tab
3. Try filtering by category
4. Try searching in the search box

## Troubleshooting

### Issue: "Invalid state" or "Callback error"
**Solution:**
- Verify Callback URLs in Auth0 exactly match: `http://localhost:5173`
- Make sure you're accessing the app at `http://localhost:5173` (not a different port)
- Clear browser cache and try again

### Issue: "Audience is invalid"
**Solution:**
- Verify `AUTH0_API_AUDIENCE` and `VITE_AUTH0_AUDIENCE` match exactly
- Check there are no extra spaces or typos
- Restart the Docker containers after changing .env

### Issue: Backend returns 401 Unauthorized
**Solution:**
- Check that AUTH0_DOMAIN is correct (without https://)
- Verify the API is created in Auth0
- Make sure the application is authorized for the API in Auth0

### Issue: Cannot connect to backend
**Solution:**
- Verify all containers are running: `docker-compose ps`
- Check backend logs: `docker-compose logs backend`
- Ensure port 8000 is not used by another application

### Issue: Database connection failed
**Solution:**
- Check database logs: `docker-compose logs db`
- Verify DATABASE_URL in backend/.env
- Try restarting: `docker-compose restart db backend`

### Issue: Frontend won't start
**Solution:**
- Check frontend logs: `docker-compose logs frontend`
- Ensure port 5173 is not used by another application
- Try: `docker-compose down && docker-compose up --build`

## Stopping the Application

### Graceful Stop
Press `Ctrl+C` in the terminal where docker-compose is running

### Complete Stop and Cleanup
```bash
docker-compose down
```

### Stop and Remove All Data (Fresh Start)
```bash
docker-compose down -v
```
⚠️ This will delete all expenses and user data!

## Development Mode

### Backend Only
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Only
```bash
cd frontend
npm install
npm run dev
```

## Production Deployment

For production deployment:
1. Use environment-specific .env files
2. Set up proper SSL certificates
3. Update Auth0 URLs to your production domain
4. Use a managed PostgreSQL database
5. Build frontend: `cd frontend && npm run build`
6. Serve built files with nginx or similar
7. Run backend with gunicorn: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app`

## Next Steps

- Explore all features in the application
- Add custom categories
- Set up recurring expenses
- Try different months in the overview
- Customize the code to fit your needs

## Support

If you encounter issues not covered in this guide:
1. Check the main README.md
2. Review the API documentation at http://localhost:8000/docs
3. Check Docker logs for specific services
4. Verify Auth0 configuration

Happy expense tracking!
