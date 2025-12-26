from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional


class ExpenseCreate(BaseModel):
    amount: float = Field(gt=0)
    description: str
    category_id: int
    date: date
    is_recurring: bool = False
    recurrence_day: Optional[int] = Field(None, ge=1, le=31)


class ExpenseUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    description: Optional[str] = None
    category_id: Optional[int] = None
    date: Optional[date] = None
    is_recurring: Optional[bool] = None
    recurrence_day: Optional[int] = Field(None, ge=1, le=31)


class ExpenseResponse(BaseModel):
    id: int
    amount: float
    description: str
    date: date
    category_id: int
    category_name: str
    is_recurring: bool
    recurrence_day: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ExpenseFilter(BaseModel):
    month: Optional[str] = None  # Format: YYYY-MM
    category_id: Optional[int] = None
    search: Optional[str] = None
