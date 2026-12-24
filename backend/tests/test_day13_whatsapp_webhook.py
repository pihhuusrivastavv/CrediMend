
import hashlib
import hmac
import json
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.base import Base
from app.core.database import get_db
from app.models.whatsapp_message import WhatsAppMessage
from app.models.whatsapp_message_status import WhatsAppMessageStatus


TEST_SECRET = "test_whatsapp_secret"

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


os.environ["WHATSAPP_APP_SECRET"] = TEST_SECRET
os.environ["WHATSAPP_VERIFY_TOKEN"] = "test_verify_token"

Base.metadata.create_all(bind=engine)

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_database():
    previous_override = app.dependency_overrides.get(get_db)

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield
    finally:
        with TestingSessionLocal() as db:
            db.query(WhatsAppMessageStatus).delete()
            db.query(WhatsAppMessage).delete()
            db.commit()

        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


def make_signature(payload):
    body = json.dumps(payload).encode("utf-8")
    signature = hmac.new(
        TEST_SECRET.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()

    return body, "sha256=" + signature


def make_payload(message_id="wamid.test123"):
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "metadata": {
                                "display_phone_number": "1234567890"
                            },
                            "messages": [
                                {
                                    "id": message_id,
                                    "from": "9876543210",
                                    "timestamp": "1735000000",
                                    "type": "text",
                                    "text": {
                                        "body": "Hello CrediMend"
                                    },
                                }
                            ],
                        }
                    }
                ]
            }
        ],
    }


def test_webhook_verification_success():
    response = client.get(
        "/webhook",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "test_verify_token",
            "hub.challenge": "test_challenge",
        },
    )

    assert response.status_code == 200
    assert response.text == "test_challenge"


def test_webhook_verification_failure():
    response = client.get(
        "/webhook",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "wrong_token",
            "hub.challenge": "test_challenge",
        },
    )

    assert response.status_code == 403


def test_incoming_message_saved():
    payload = make_payload()
    body, signature = make_signature(payload)

    response = client.post(
        "/webhook",
        content=body,
        headers={"X-Hub-Signature-256": signature},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "processed"

    with TestingSessionLocal() as db:
        message = db.query(WhatsAppMessage).filter_by(
            message_id="wamid.test123"
        ).first()

        assert message is not None
        assert message.direction == "incoming"
        assert message.message_body == "Hello CrediMend"
        assert message.status == "received"

        status = db.query(WhatsAppMessageStatus).filter_by(
            whatsapp_message_id=message.id
        ).first()

        assert status is not None
        assert status.status == "received"


def test_duplicate_incoming_message_ignored():
    payload = make_payload()
    body, signature = make_signature(payload)

    for _ in range(2):
        response = client.post(
            "/webhook",
            content=body,
            headers={"X-Hub-Signature-256": signature},
        )
        assert response.status_code == 200

    with TestingSessionLocal() as db:
        assert db.query(WhatsAppMessage).filter_by(
            message_id="wamid.test123"
        ).count() == 1

        assert db.query(WhatsAppMessageStatus).count() == 1


def test_missing_signature():
    response = client.post(
        "/webhook",
        content=b'{"object":"whatsapp_business_account"}',
    )

    assert response.status_code == 403


def test_invalid_signature():
    response = client.post(
        "/webhook",
        content=b'{"object":"whatsapp_business_account"}',
        headers={"X-Hub-Signature-256": "sha256=invalid"},
    )

    assert response.status_code == 403


def test_invalid_json():
    body = b"invalid json"
    signature = "sha256=" + hmac.new(
        TEST_SECRET.encode(),
        body,
        hashlib.sha256,
    ).hexdigest()

    response = client.post(
        "/webhook",
        content=body,
        headers={"X-Hub-Signature-256": signature},
    )

    assert response.status_code == 400


def test_unknown_webhook_object_ignored():
    payload = {"object": "unknown"}
    body, signature = make_signature(payload)

    response = client.post(
        "/webhook",
        content=body,
        headers={"X-Hub-Signature-256": signature},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "processed"

    with TestingSessionLocal() as db:
        assert db.query(WhatsAppMessage).count() == 0


@pytest.mark.parametrize(
    "status_value",
    ["sent", "delivered", "read", "failed"],
)
def test_message_status_processing(status_value):
    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "metadata": {
                                "display_phone_number": "1234567890"
                            },
                            "statuses": [
                                {
                                    "id": "wamid.status123",
                                    "status": status_value,
                                    "timestamp": "1735000000",
                                    "recipient_id": "9876543210",
                                }
                            ],
                        }
                    }
                ]
            }
        ],
    }

    body, signature = make_signature(payload)

    response = client.post(
        "/webhook",
        content=body,
        headers={"X-Hub-Signature-256": signature},
    )

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        message = db.query(WhatsAppMessage).filter_by(
            message_id="wamid.status123"
        ).first()

        assert message is not None
        assert message.status == status_value

        status = db.query(WhatsAppMessageStatus).filter_by(
            whatsapp_message_id=message.id
        ).first()

        assert status is not None
        assert status.status == status_value


def test_unknown_message_status_ignored():
    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "statuses": [
                                {
                                    "id": "wamid.unknown",
                                    "status": "unknown",
                                }
                            ]
                        }
                    }
                ]
            }
        ],
    }

    body, signature = make_signature(payload)

    response = client.post(
        "/webhook",
        content=body,
        headers={"X-Hub-Signature-256": signature},
    )

    assert response.status_code == 200

    with TestingSessionLocal() as db:
        assert db.query(WhatsAppMessage).count() == 0
