# API Reference

Complete reference for the Expense Tracker API endpoints.

**Base URL:** `http://localhost:8080/api`

**Interactive Documentation:** `http://localhost:8080/docs`

**Authentication:** All endpoints (except `/auth/health`) require a valid JWT token from Auth0 in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

**Note:** When using the API through the nginx proxy, all endpoints are prefixed with `/api`. The frontend automatically uses this prefix.

## Authentication Endpoints

### Get Current User
Auto-provisions user on first login.

```http
GET /auth/me
```

**Response:**
```json
{
  "auth0_id": "auth0|123456789",
  "email": "user@example.com",
  "name": "John Doe",
  "created_at": "2024-01-15T10:30:00"
}
```

### Health Check
Public endpoint for health monitoring.

```http
GET /auth/health
```

**Response:**
```json
{
  "status": "healthy"
}
```

## Category Endpoints

### List Categories
Get all categories for the authenticated user.

```http
GET /categories
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Food",
    "is_default": true,
    "created_at": "2024-01-15T10:30:00"
  }
]
```

### Create Category
Create a new custom category.

```http
POST /categories
Content-Type: application/json

{
  "name": "Healthcare"
}
```

**Response:** `201 Created`
```json
{
  "id": 7,
  "name": "Healthcare",
  "is_default": false,
  "created_at": "2024-01-15T10:30:00"
}
```

### Delete Category
Delete a custom category (cannot delete default categories).

```http
DELETE /categories/{category_id}
```

**Response:** `204 No Content`

## Expense Endpoints

### List Expenses
Get expenses with optional filters.

```http
GET /expenses?month=2024-01&category_id=1&search=grocery
```

**Query Parameters:**
- `month` (optional): Filter by month in YYYY-MM format
- `category_id` (optional): Filter by category ID
- `search` (optional): Search in description (case-insensitive)

**Response:**
```json
[
  {
    "id": 1,
    "amount": 50.00,
    "description": "Weekly groceries",
    "date": "2024-01-15",
    "category_id": 1,
    "category_name": "Food",
    "is_recurring": false,
    "recurrence_day": null,
    "created_at": "2024-01-15T10:30:00"
  }
]
```

### Create Expense
Add a new expense.

```http
POST /expenses
Content-Type: application/json

{
  "amount": 50.00,
  "description": "Weekly groceries",
  "category_id": 1,
  "date": "2024-01-15",
  "is_recurring": false
}
```

**For Recurring Expenses:**
```json
{
  "amount": 1200.00,
  "description": "Monthly rent",
  "category_id": 4,
  "date": "2024-01-01",
  "is_recurring": true,
  "recurrence_day": 1
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "amount": 50.00,
  "description": "Weekly groceries",
  "date": "2024-01-15",
  "category_id": 1,
  "category_name": "Food",
  "is_recurring": false,
  "recurrence_day": null,
  "created_at": "2024-01-15T10:30:00"
}
```

### Get Expense
Get a specific expense by ID.

```http
GET /expenses/{expense_id}
```

**Response:**
```json
{
  "id": 1,
  "amount": 50.00,
  "description": "Weekly groceries",
  "date": "2024-01-15",
  "category_id": 1,
  "category_name": "Food",
  "is_recurring": false,
  "recurrence_day": null,
  "created_at": "2024-01-15T10:30:00"
}
```

### Update Expense
Update an existing expense.

```http
PUT /expenses/{expense_id}
Content-Type: application/json

{
  "amount": 55.00,
  "description": "Weekly groceries - updated"
}
```

**Note:** All fields are optional. Only provided fields will be updated.

**Response:**
```json
{
  "id": 1,
  "amount": 55.00,
  "description": "Weekly groceries - updated",
  "date": "2024-01-15",
  "category_id": 1,
  "category_name": "Food",
  "is_recurring": false,
  "recurrence_day": null,
  "created_at": "2024-01-15T10:30:00"
}
```

### Delete Expense
Delete an expense.

```http
DELETE /expenses/{expense_id}
```

**Response:** `204 No Content`

### Generate Recurring Expenses
Generate recurring expenses for the current month.

```http
POST /expenses/generate-recurring
```

**Response:**
```json
{
  "created": 3,
  "message": "Generated 3 recurring expenses"
}
```

**How it works:**
- Finds all expenses marked as `is_recurring: true`
- For each recurring template, creates a new expense for the current month
- Uses the `recurrence_day` to set the date
- Skips if already generated for the current month
- Only creates expenses for dates up to today

## Budget Endpoints

### List All Budgets
Get all budgets for the authenticated user.

```http
GET /budgets
```

**Response:**
```json
[
  {
    "id": 1,
    "month": "2024-01",
    "amount": 2000.00,
    "created_at": "2024-01-15T10:30:00"
  }
]
```

### Get Budget by Month
Get budget for a specific month.

```http
GET /budgets/{month}
```

**Path Parameter:**
- `month`: Month in YYYY-MM format (e.g., "2024-01")

**Response:**
```json
{
  "id": 1,
  "month": "2024-01",
  "amount": 2000.00,
  "created_at": "2024-01-15T10:30:00"
}
```

### Create Budget
Create a budget for a specific month.

```http
POST /budgets
Content-Type: application/json

{
  "month": "2024-01",
  "amount": 2000.00
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "month": "2024-01",
  "amount": 2000.00,
  "created_at": "2024-01-15T10:30:00"
}
```

### Update Budget
Update budget for a specific month.

```http
PUT /budgets/{month}
Content-Type: application/json

{
  "amount": 2500.00
}
```

**Response:**
```json
{
  "id": 1,
  "month": "2024-01",
  "amount": 2500.00,
  "created_at": "2024-01-15T10:30:00"
}
```

### Delete Budget
Delete budget for a specific month.

```http
DELETE /budgets/{month}
```

**Response:** `204 No Content`

## Analytics Endpoints

### Monthly Overview
Get comprehensive monthly overview with spending breakdown.

```http
GET /analytics/monthly/{month}
```

**Path Parameter:**
- `month`: Month in YYYY-MM format (e.g., "2024-01")

**Response:**
```json
{
  "month": "2024-01",
  "total_spent": 1450.00,
  "budget": 2000.00,
  "budget_remaining": 550.00,
  "category_breakdown": [
    {
      "category_id": 1,
      "category_name": "Food",
      "total": 600.00,
      "percentage": 41.38
    },
    {
      "category_id": 2,
      "category_name": "Transport",
      "total": 350.00,
      "percentage": 24.14
    },
    {
      "category_id": 3,
      "category_name": "Entertainment",
      "total": 250.00,
      "percentage": 17.24
    },
    {
      "category_id": 4,
      "category_name": "Bills",
      "total": 150.00,
      "percentage": 10.34
    },
    {
      "category_id": 5,
      "category_name": "Shopping",
      "total": 100.00,
      "percentage": 6.90
    }
  ]
}
```

**Fields Explained:**
- `total_spent`: Sum of all expenses for the month
- `budget`: Budget set for the month (0 if no budget set)
- `budget_remaining`: Budget minus total spent (can be negative)
- `category_breakdown`: Array of spending per category, sorted by total descending
  - `total`: Total amount spent in this category
  - `percentage`: Percentage of total spending

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid month format. Use YYYY-MM"
}
```

### 401 Unauthorized
```json
{
  "detail": "Token has expired"
}
```

### 404 Not Found
```json
{
  "detail": "Expense not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "amount"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt"
    }
  ]
}
```

## Rate Limits

Currently, there are no rate limits implemented. For production use, consider implementing rate limiting middleware.

## CORS

The API allows requests from:
- `http://localhost:5173` (default frontend development server)
- `http://localhost:3000` (alternative frontend port)

Configure additional origins in the `CORS_ORIGINS` environment variable.

## Interactive Documentation

For interactive API documentation with the ability to test endpoints:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
