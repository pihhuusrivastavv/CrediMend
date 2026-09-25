from fastapi import APIRouter
from pydantic import BaseModel

from app.services.auth_service import send_otp, verify_otp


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
def verify_user_otp(data: OTPVerifyRequest):
    response = verify_otp(data.email, data.token)

    return {
        "message": "OTP verified successfully",
        "user_id": str(response.user.id)
    }