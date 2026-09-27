from fastapi import APIRouter, Depends, Query, status
from uuid import UUID
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.services import transaction_service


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
    "/{transaction_id}",
    response_model=TransactionResponse,
)
def get_transaction(
    transaction_id: UUID,
    db: Session = Depends(get_db),
):
    return transaction_service.get_transaction_by_id(db, transaction_id)


@router.get(
    "/",
    response_model=list[TransactionResponse],
)
def get_customer_transactions(
    customer_id: UUID = Query(...),
    db: Session = Depends(get_db),
):
    return transaction_service.get_transactions_by_customer(
        db, customer_id
    )
