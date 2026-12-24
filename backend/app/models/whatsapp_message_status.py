
import uuid

from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base


class WhatsAppMessageStatus(Base):
    __tablename__ = "whatsapp_message_statuses"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    whatsapp_message_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("whatsapp_messages.id"),
        nullable=False,
        index=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    error_details: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    event_timestamp: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
