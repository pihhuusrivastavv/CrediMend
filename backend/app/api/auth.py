from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import UserCreate
from app.services.auth_service import send_otp, verify_otp
from app.services.user_service import (
    get_user_by_email_address,
    link_supabase_user,
)
from app.api.dependencies import get_current_supabase_user



router = APIRouter(prefix="/auth", tags=["Authentication"])


class OTPRequest(BaseModel):
    email: str


@router.post("/send-otp")
def request_otp(data: OTPRequest):
    send_otp(data.email)

    return {
        "message": "OTP sent successfully"
    }


class OTPVerifyRequest(BaseModel):
    email: str
    token: str


@router.post("/verify-otp")
def verify_user_otp(
    data: OTPVerifyRequest,
    db: Session = Depends(get_db)
):
    response = verify_otp(data.email, data.token)

    supabase_user_id = response.user.id

    user = get_user_by_email_address(
        db=db,
        email=data.email
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="CrediMend user profile not found"
        )

    linked_user = link_supabase_user(
        db=db,
        user_id=user.id,
        supabase_user_id=supabase_user_id
    )

    if linked_user is None:
        raise HTTPException(
            status_code=409,
            detail="Supabase account is already linked to another user"
        )

    return {
        "message": "OTP verified successfully",
        "user_id": str(linked_user.id)
    }

@router.get("/me")
def get_current_user(
    user=Depends(get_current_supabase_user)
):
    return {
        "supabase_user_id": str(user.id),
        "email": user.email
    }