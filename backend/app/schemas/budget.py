from pydantic import BaseModel, Field
from datetime import datetime


class BudgetCreate(BaseModel):
    month: str  # Format: YYYY-MM
    amount: float = Field(gt=0)


class BudgetUpdate(BaseModel):
    amount: float = Field(gt=0)


class BudgetResponse(BaseModel):
    id: int
    month: str
    amount: float
    created_at: datetime

    class Config:
        from_attributes = True
