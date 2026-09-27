from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TransactionCreate(BaseModel):
    customer_id: UUID
    total_amount: float = Field(gt=0)
    transaction_date: datetime
    status: str
    note: str | None = None


class TransactionResponse(BaseModel):
    id: UUID
    customer_id: UUID
    total_amount: float
    transaction_date: datetime
    status: str
    note: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
