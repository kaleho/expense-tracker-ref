from pydantic import BaseModel
from typing import List


class CategoryBreakdown(BaseModel):
    category_id: int
    category_name: str
    total: float
    percentage: float


class MonthlyOverview(BaseModel):
    month: str
    total_spent: float
    budget: float
    budget_remaining: float
    category_breakdown: List[CategoryBreakdown]
