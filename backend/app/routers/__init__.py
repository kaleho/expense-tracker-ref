from .auth import router as auth_router
from .expenses import router as expenses_router
from .categories import router as categories_router
from .budgets import router as budgets_router
from .analytics import router as analytics_router

__all__ = [
    "auth_router",
    "expenses_router",
    "categories_router",
    "budgets_router",
    "analytics_router"
]
