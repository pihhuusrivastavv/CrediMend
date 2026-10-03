from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from supabase_auth.errors import AuthApiError
import httpx

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.auth_service import (
    send_signup_otp,
    send_signin_otp,
    verify_otp,
)
from app.services.user_service import (
    create_user_profile,
    get_user_by_email_address,
    link_supabase_user,
)
from app.api.dependencies import get_current_supabase_user


router = APIRouter(prefix="/auth", tags=["Authentication"])


class OTPRequest(BaseModel):
    email: str


@router.post("/send-signup-otp")
def request_signup_otp(data: OTPRequest):
    send_signup_otp(data.email)

    return {
        "message": "OTP sent successfully"
    }


@router.post("/send-signin-otp")
def request_signin_otp(
    data: OTPRequest,
    db: Session = Depends(get_db)
):
    user = get_user_by_email_address(
        db=db,
        email=data.email
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not registered"
        )

    try:
        send_signin_otp(data.email)

    except AuthApiError as exc:
        message = str(exc)

        if "security purposes" in message.lower():
            raise HTTPException(
                status_code=429,
                detail="Please wait a few seconds before requesting another OTP."
            )

        raise HTTPException(
            status_code=502,
            detail="OTP service is temporarily unavailable. Please try again."
        )

    except httpx.ReadTimeout:
        raise HTTPException(
            status_code=504,
            detail="OTP service timed out. Please try again."
        )

    return {
        "message": "OTP sent successfully"
    }

class OTPVerifyRequest(BaseModel):
    email: str
    token: str
    name: str | None = None
    phone: str | None = None


@router.post("/verify-otp")
def verify_user_otp(
    data: OTPVerifyRequest,
    db: Session = Depends(get_db)
):
    # First verify the OTP with Supabase.
    response = verify_otp(data.email, data.token)

    supabase_user_id = response.user.id

    # Check whether a CrediMend user already exists for this email.
    user = get_user_by_email_address(
        db=db,
        email=data.email
    )

    # If this is a new signup, create the local user only
    # AFTER Supabase successfully verifies the OTP.
    if user is None:
        user = create_user_profile(
            db=db,
            name=data.name,
            phone=data.phone,
            email=data.email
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
        "user_id": str(linked_user.id),
        "access_token": response.session.access_token
    }


@router.get("/me")
def get_current_user(
    user=Depends(get_current_supabase_user),
    db: Session = Depends(get_db)
):
    local_user = get_user_by_supabase_user_id(
        db=db,
        supabase_user_id=user.id
    )

    if local_user is None:
        raise HTTPException(
            status_code=404,
            detail="CrediMend user profile not found"
        )

    return {
        "supabase_user_id": str(user.id),
        "email": user.email,
        "name": local_user.name
    }