from pydantic import BaseModel
from datetime import datetime


class CategoryCreate(BaseModel):
    name: str


class CategoryResponse(BaseModel):
    id: int
    name: str
    is_default: bool
    created_at: datetime

    class Config:
        from_attributes = True
