from fastapi import APIRouter, Depends, Query, status, HTTPException
from uuid import UUID
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.services import transaction_service
from app.api.dependencies import get_current_supabase_user
from app.repositories import user as user_repository
from app.repositories import shop as shop_repository

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_transaction(
    transaction_data: TransactionCreate,
    db: Session = Depends(get_db),
):
    return transaction_service.create_transaction(db, transaction_data)

@router.get(
    "/",
    response_model=list[TransactionResponse],
)
def get_customer_transactions(
    customer_id: UUID = Query(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_supabase_user),
):
    credimend_user = user_repository.get_user_by_supabase_id(
        db,
        UUID(current_user.id),
    )

    if credimend_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CrediMend user not found",
        )

    shop = shop_repository.get_shop_by_owner_id(
        db,
        credimend_user.id,
    )

    if shop is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found",
        )

    return transaction_service.get_transactions_by_customer(
        db,
        customer_id,
        shop.id,
    )
@router.get(
    "/history",
    response_model=list[TransactionResponse],
)
def get_shop_transactions(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_supabase_user),
):
    credimend_user = user_repository.get_user_by_supabase_id(
        db,
        UUID(current_user.id),
    )

    if credimend_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CrediMend user not found",
        )

    shop = shop_repository.get_shop_by_owner_id(
        db,
        credimend_user.id,
    )

    if shop is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shop not found",
        )

    return transaction_service.get_transactions_by_shop(
        db,
        shop.id,
    )

@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse,
)
def get_transaction(
    transaction_id: UUID,
    db: Session = Depends(get_db),
):
    return transaction_service.get_transaction_by_id(db, transaction_id)




