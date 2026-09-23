import uuid

from sqlalchemy import String, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.credit_transaction import CreditTransaction

class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    credit_transaction_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("credit_transactions.id"),
        nullable=False
    )

    amount: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    payment_method: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    payment_date: Mapped[DateTime] = mapped_column(
        DateTime,
        nullable=False
    )

    reference_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime,
        nullable=False
    )

    credit_transaction: Mapped["CreditTransaction"] = relationship(
       back_populates="payments"
    )