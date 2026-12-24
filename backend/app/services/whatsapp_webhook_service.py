
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.whatsapp_message import WhatsAppMessage
from app.models.whatsapp_message_status import WhatsAppMessageStatus


STATUS_PRIORITY = {
    "sent": 1,
    "delivered": 2,
    "read": 3,
    "failed": 4,
}


def convert_timestamp(value):
    if not value:
        return None

    try:
        return datetime.fromtimestamp(
            int(value),
            tz=timezone.utc
        )
    except (ValueError, TypeError, OverflowError):
        return None


def process_incoming_message(db: Session, message: dict, metadata: dict):
    message_id = message.get("id")

    if not message_id:
        return

    existing = db.query(WhatsAppMessage).filter(
        WhatsAppMessage.message_id == message_id
    ).first()

    if existing:
        return

    sender = message.get("from", "")
    recipient = metadata.get("display_phone_number", "")
    message_type = message.get("type", "unknown")

    message_body = None

    if message_type == "text":
        message_body = message.get("text", {}).get("body")

    whatsapp_message = WhatsAppMessage(
        message_id=message_id,
        direction="incoming",
        sender_phone=sender,
        recipient_phone=recipient,
        message_type=message_type,
        message_body=message_body,
        status="received",
        event_timestamp=convert_timestamp(
            message.get("timestamp")
        )
    )

    db.add(whatsapp_message)
    db.flush()

    status_event = WhatsAppMessageStatus(
        whatsapp_message_id=whatsapp_message.id,
        status="received",
        event_timestamp=whatsapp_message.event_timestamp
    )

    db.add(status_event)


def process_message_status(db: Session, status_data: dict, metadata: dict):
    message_id = status_data.get("id")
    status_value = status_data.get("status")

    if not message_id or status_value not in STATUS_PRIORITY:
        return

    event_timestamp = convert_timestamp(
        status_data.get("timestamp")
    )

    message = db.query(WhatsAppMessage).filter(
        WhatsAppMessage.message_id == message_id
    ).first()

    if message is None:
        message = WhatsAppMessage(
            message_id=message_id,
            direction="outgoing",
            sender_phone=metadata.get("display_phone_number", ""),
            recipient_phone=status_data.get("recipient_id", ""),
            message_type="unknown",
            status=status_value,
            event_timestamp=event_timestamp
        )

        db.add(message)
        db.flush()

    error_details = None

    errors = status_data.get("errors", [])

    if errors:
        error_details = str(errors)

    duplicate = db.query(WhatsAppMessageStatus).filter(
        WhatsAppMessageStatus.whatsapp_message_id == message.id,
        WhatsAppMessageStatus.status == status_value,
        WhatsAppMessageStatus.event_timestamp == event_timestamp
    ).first()

    if duplicate:
        return

    status_event = WhatsAppMessageStatus(
        whatsapp_message_id=message.id,
        status=status_value,
        error_details=error_details,
        event_timestamp=event_timestamp
    )

    db.add(status_event)

    current_priority = STATUS_PRIORITY.get(message.status, 0)
    new_priority = STATUS_PRIORITY[status_value]

    if new_priority > current_priority:
        message.status = status_value

    if status_value == "failed":
        message.status = "failed"


def process_webhook_payload(db: Session, payload: dict):
    if payload.get("object") != "whatsapp_business_account":
        return

    try:
        entries = payload.get("entry", [])

        for entry in entries:
            for change in entry.get("changes", []):
                value = change.get("value", {})
                metadata = value.get("metadata", {})

                for message in value.get("messages", []):
                    process_incoming_message(
                        db,
                        message,
                        metadata
                    )

                for status_data in value.get("statuses", []):
                    process_message_status(
                        db,
                        status_data,
                        metadata
                    )

        db.commit()

    except Exception:
        db.rollback()
        raise
