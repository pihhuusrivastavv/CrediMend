import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import (
    create_user_profile,
    get_user_by_email_address,
)

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse)
def create_user_api(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    if user_data.email:
        existing_user = get_user_by_email_address(
            db=db,
            email=user_data.email
        )

        if existing_user is not None:
            raise HTTPException(
                status_code=409,
                detail="User with this email already exists"
            )

    user = create_user_profile(
        db=db,
        name=user_data.name,
        phone=user_data.phone,
        email=user_data.email
    )

    return UserResponse(
        id=str(user.id),
        name=user.name,
        phone=user.phone,
        email=user.email
    )
