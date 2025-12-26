from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List
from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.expense import Expense
from app.models.budget import Budget
from app.models.category import Category
from app.schemas.analytics import MonthlyOverview, CategoryBreakdown

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/monthly/{month}", response_model=MonthlyOverview)
async def get_monthly_overview(
    month: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get monthly overview with total spent and category breakdown.
    Month format: YYYY-MM
    """
    try:
        year, month_num = map(int, month.split("-"))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid month format. Use YYYY-MM"
        )

    # Get total spent for the month
    total_spent = db.query(func.sum(Expense.amount)).filter(
        Expense.user_id == user_id,
        extract('year', Expense.date) == year,
        extract('month', Expense.date) == month_num
    ).scalar() or 0.0

    # Get budget for the month
    budget_record = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.month == month
    ).first()

    budget_amount = budget_record.amount if budget_record else 0.0
    budget_remaining = budget_amount - total_spent

    # Get category breakdown
    category_totals = db.query(
        Expense.category_id,
        Category.name,
        func.sum(Expense.amount).label('total')
    ).join(
        Category, Expense.category_id == Category.id
    ).filter(
        Expense.user_id == user_id,
        extract('year', Expense.date) == year,
        extract('month', Expense.date) == month_num
    ).group_by(
        Expense.category_id,
        Category.name
    ).all()

    # Calculate percentages
    breakdown = []
    for category_id, category_name, total in category_totals:
        percentage = (total / total_spent * 100) if total_spent > 0 else 0
        breakdown.append(CategoryBreakdown(
            category_id=category_id,
            category_name=category_name,
            total=total,
            percentage=round(percentage, 2)
        ))

    # Sort by total descending
    breakdown.sort(key=lambda x: x.total, reverse=True)

    return MonthlyOverview(
        month=month,
        total_spent=total_spent,
        budget=budget_amount,
        budget_remaining=budget_remaining,
        category_breakdown=breakdown
    )
