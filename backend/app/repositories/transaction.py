from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import UUID

from app.models.credit_transaction import CreditTransaction


def create_transaction(db: Session, transaction: CreditTransaction):
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def get_transaction_by_id(db: Session, transaction_id: UUID):
    statement = select(CreditTransaction).where(
        CreditTransaction.id == transaction_id
    )
    return db.execute(statement).scalar_one_or_none()


def get_transactions_by_customer(db: Session, customer_id: UUID):
    statement = (
        select(CreditTransaction)
        .where(CreditTransaction.customer_id == customer_id)
        .order_by(CreditTransaction.transaction_date.desc())
    )
    return db.execute(statement).scalars().all()

def get_transactions_by_shop(
    db: Session,
    shop_id: UUID
):
    statement = (
        select(CreditTransaction)
        .join(
            CreditTransaction.customer
        )
        .where(
            CreditTransaction.customer.has(
                shop_id=shop_id
            )
        )
        .order_by(
            CreditTransaction.transaction_date.desc()
        )
    )

    return db.execute(statement).scalars().all()
