from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_supabase_user
from app.schemas.shop import ShopProfileCreate, ShopProfileResponse
from app.services.user_service import get_user_by_supabase_user_id
from app.services.shop_service import (
    get_shop_for_user,
    create_shop_for_user,
)


router = APIRouter(
    prefix="/shops",
    tags=["Shops"]
)


@router.get("/me")
def get_my_shop(
    supabase_user=Depends(get_current_supabase_user),
    db: Session = Depends(get_db)
):
    user = get_user_by_supabase_user_id(
        db=db,
        supabase_user_id=supabase_user.id
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="CrediMend user profile not found"
        )

    shop = get_shop_for_user(
        db=db,
        owner_id=user.id
    )

    if shop is None:
        raise HTTPException(
            status_code=404,
            detail="Shop not found"
        )

    return {
        "id": str(shop.id),
        "owner_id": str(shop.owner_id),
        "name": shop.name,
        "phone": shop.phone,
        "address": shop.address
    }

@router.post("/me", response_model=ShopProfileResponse)
def create_my_shop(
    data: ShopProfileCreate,
    supabase_user=Depends(get_current_supabase_user),
    db: Session = Depends(get_db)
):
    user = get_user_by_supabase_user_id(
        db=db,
        supabase_user_id=supabase_user.id
    )

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="CrediMend user profile not found"
        )

    existing_shop = get_shop_for_user(
        db=db,
        owner_id=user.id
    )

    if existing_shop is not None:
        raise HTTPException(
            status_code=409,
            detail="Shop already exists"
        )

    shop = create_shop_for_user(
        db=db,
        owner_id=user.id,
        name=data.name,
        phone=data.phone,
        address=data.address
    )

    return {
        "id": str(shop.id),
        "owner_id": str(shop.owner_id),
        "name": shop.name,
        "phone": shop.phone,
        "address": shop.address
    }