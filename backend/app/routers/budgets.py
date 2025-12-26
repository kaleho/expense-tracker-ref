from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.budget import Budget
from app.schemas.budget import BudgetCreate, BudgetUpdate, BudgetResponse

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.get("", response_model=List[BudgetResponse])
async def get_budgets(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all budgets for the current user"""
    budgets = db.query(Budget).filter(Budget.user_id == user_id).order_by(Budget.month.desc()).all()
    return budgets


@router.get("/{month}", response_model=BudgetResponse)
async def get_budget_by_month(
    month: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get budget for a specific month"""
    budget = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.month == month
    ).first()

    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found for this month"
        )

    return budget


@router.post("", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
async def create_budget(
    budget: BudgetCreate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a budget for a specific month"""
    # Check if budget already exists for this month
    existing = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.month == budget.month
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Budget already exists for this month. Use PUT to update."
        )

    db_budget = Budget(
        user_id=user_id,
        month=budget.month,
        amount=budget.amount
    )
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return db_budget


@router.put("/{month}", response_model=BudgetResponse)
async def update_budget(
    month: str,
    budget_update: BudgetUpdate,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update budget for a specific month"""
    budget = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.month == month
    ).first()

    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )

    budget.amount = budget_update.amount
    db.commit()
    db.refresh(budget)
    return budget


@router.delete("/{month}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget(
    month: str,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete budget for a specific month"""
    budget = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.month == month
    ).first()

    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found"
        )

    db.delete(budget)
    db.commit()
    return None
