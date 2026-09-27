from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.services.auth_service import get_supabase_user


security = HTTPBearer()


def get_current_supabase_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    access_token = credentials.credentials

    try:
        user = get_supabase_user(access_token)
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token"
        )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    return user