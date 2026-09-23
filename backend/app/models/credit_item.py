import uuid

from sqlalchemy import String, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.base import Base


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.credit_transaction import CreditTransaction

class CreditItem(Base):
    __tablename__ = "credit_items"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    credit_transaction_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("credit_transactions.id"),
        nullable=False
    )

    item_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    quantity: Mapped[int] = mapped_column(
        nullable=False
    )

    unit_price: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    total_price: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    credit_transaction: Mapped["CreditTransaction"] = relationship(
    back_populates="items"
    )