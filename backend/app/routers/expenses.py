from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import extract, or_
from typing import List, Optional
from datetime import datetime, date
from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.expense import Expense
from app.models.category import Category
from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseResponse

router = APIRouter(prefix="/expenses", tags=["expenses"])


def expense_to_response(expense: Expense) -> dict:
    """Convert Expense model to response dict with category name"""
    return {
        "id": expense.id,
        "amount": expense.amount,
        "description": expense.description,
        "date": expense.date,
        "category_id": expense.category_id,
        "category_name": expense.category.name,
        "is_recurring": expense.is_recurring,
        "recurrence_day": expense.recurrence_day,
        "created_at": expense.created_at
    }


@router.get("", response_model=List[ExpenseResponse])
async def get_expenses(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    month: Optional[str] = Query(None, description="Filter by month (YYYY-MM)"),
    category_id: Optional[int] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search in description")
):
    """Get all expenses for the current user with optional filters"""
    query = db.query(Expense).filter(Expense.user_id == user_id)

    # Filter by month
    if month:
        try:
            year, month_num = map(int, month.split("-"))
            query = query.filter(
                extract('year', Expense.date) == year,
                extract('month', Expense.date) == month_num
            )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid month format. Use YYYY-MM"
            )

    # Filter by category
    if category_id:
        query = query.filter(Expense.category_id == category_id)

    # Search in description
    if search:
        query = query.filter(Expense.description.ilike(f"%{search}%"))

    expenses = query.order_by(Expense.date.desc()).all()
    return [expense_to_response(exp) for exp in expenses]


@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(
    expense: ExpenseCreate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new expense"""
    # Verify category belongs to user
    category = db.query(Category).filter(
        Category.id == expense.category_id,
        Category.user_id == user_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    # Set recurrence_day to expense date's day if recurring and not provided
    recurrence_day = expense.recurrence_day
    if expense.is_recurring and not recurrence_day:
        recurrence_day = expense.date.day

    db_expense = Expense(
        amount=expense.amount,
        description=expense.description,
        date=expense.date,
        category_id=expense.category_id,
        user_id=user_id,
        is_recurring=expense.is_recurring,
        recurrence_day=recurrence_day,
        last_generated=expense.date if expense.is_recurring else None
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return expense_to_response(db_expense)


@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(
    expense_id: int,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific expense"""
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == user_id
    ).first()

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    return expense_to_response(expense)


@router.put("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: int,
    expense_update: ExpenseUpdate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an existing expense"""
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == user_id
    ).first()

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    # Verify category if being updated
    if expense_update.category_id:
        category = db.query(Category).filter(
            Category.id == expense_update.category_id,
            Category.user_id == user_id
        ).first()

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

    # Update fields
    update_data = expense_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(expense, field, value)

    # Auto-set recurrence_day if is_recurring is being set to True
    if expense_update.is_recurring and expense.is_recurring and not expense.recurrence_day:
        expense.recurrence_day = expense.date.day

    db.commit()
    db.refresh(expense)
    return expense_to_response(expense)


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    expense_id: int,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an expense"""
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == user_id
    ).first()

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    db.delete(expense)
    db.commit()
    return None


@router.post("/generate-recurring", status_code=status.HTTP_200_OK)
async def generate_recurring_expenses(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate recurring expenses for the current month.
    This should be called periodically (e.g., via cron job or manually).
    """
    current_date = date.today()
    current_month_start = date(current_date.year, current_date.month, 1)

    # Find all recurring expenses
    recurring_expenses = db.query(Expense).filter(
        Expense.user_id == user_id,
        Expense.is_recurring == True
    ).all()

    created_count = 0

    for template in recurring_expenses:
        # Check if we've already generated for this month
        if template.last_generated and template.last_generated >= current_month_start:
            continue

        # Calculate the date for this month's recurring expense
        try:
            new_date = date(
                current_date.year,
                current_date.month,
                min(template.recurrence_day, 28)  # Handle month-end edge cases
            )
        except ValueError:
            continue

        # Only create if the date is today or in the past (not future)
        if new_date <= current_date:
            new_expense = Expense(
                amount=template.amount,
                description=template.description,
                date=new_date,
                category_id=template.category_id,
                user_id=user_id,
                is_recurring=False  # Generated expenses are not recurring themselves
            )
            db.add(new_expense)

            # Update last_generated date
            template.last_generated = new_date
            created_count += 1

    db.commit()

    return {"created": created_count, "message": f"Generated {created_count} recurring expenses"}
