from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.credit_transaction import CreditTransaction
from app.repositories import customer as customer_repository
from app.repositories import transaction as transaction_repository
from app.schemas.transaction import TransactionCreate


def create_transaction(db: Session, transaction_data: TransactionCreate):
    customer = customer_repository.get_customer_by_id(
        db, transaction_data.customer_id
    )

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    if transaction_data.transaction_date > datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transaction date cannot be in the future",
        )

    transaction = CreditTransaction(
        customer_id=transaction_data.customer_id,
        total_amount=transaction_data.total_amount,
        transaction_date=transaction_data.transaction_date,
        status=transaction_data.status,
        note=transaction_data.note,
        created_at=datetime.now(),
    )

    return transaction_repository.create_transaction(db, transaction)


def get_transaction_by_id(db: Session, transaction_id: UUID):
    transaction = transaction_repository.get_transaction_by_id(
        db, transaction_id
    )

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    return transaction


def get_transactions_by_customer(
    db: Session,
    customer_id: UUID,
    shop_id: UUID,
):
    customer = customer_repository.get_customer_by_id(
        db,
        customer_id,
    )

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    if customer.shop_id != shop_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    return transaction_repository.get_transactions_by_customer(
        db,
        customer_id,
    )
def get_transactions_by_shop(
    db: Session,
    shop_id: UUID,
):
    return transaction_repository.get_transactions_by_shop(
        db,
        shop_id,
    )