from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user, verify_token
from app.models.user import User
from app.models.category import Category
from app.schemas.user import UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])

DEFAULT_CATEGORIES = ["Food", "Transport", "Entertainment", "Bills", "Shopping", "Other"]


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    token_payload: dict = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Get current user info. Auto-provision user if first login.
    """
    auth0_id = token_payload.get("sub")
    email = token_payload.get("email", "")
    name = token_payload.get("name")

    # Check if user exists
    user = db.query(User).filter(User.auth0_id == auth0_id).first()

    # Auto-provision user on first login
    if not user:
        user = User(
            auth0_id=auth0_id,
            email=email,
            name=name
        )
        db.add(user)
        db.flush()

        # Create default categories for new user
        for category_name in DEFAULT_CATEGORIES:
            category = Category(
                name=category_name,
                user_id=user.auth0_id,
                is_default=True
            )
            db.add(category)

        db.commit()
        db.refresh(user)

    return user


@router.get("/health")
async def health_check():
    """Public health check endpoint"""
    return {"status": "healthy"}
