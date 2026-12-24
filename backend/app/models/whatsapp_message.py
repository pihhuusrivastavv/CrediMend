
import uuid

from datetime import datetime

from sqlalchemy import String, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base


class WhatsAppMessage(Base):
    __tablename__ = "whatsapp_messages"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    message_id: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    direction: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    sender_phone: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    recipient_phone: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    message_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    message_body: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="received"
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
