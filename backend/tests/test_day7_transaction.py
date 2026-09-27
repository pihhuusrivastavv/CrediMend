from datetime import datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_create_transaction_invalid_customer():
    response = client.post(
        "/transactions/",
        json={
            "customer_id": str(uuid4()),
            "total_amount": 500.00,
            "transaction_date": datetime.now().isoformat(),
            "status": "pending",
            "note": "Invalid customer test",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"


def test_create_transaction_success():
    customer_id = "806119c5-1aa6-45c8-9ace-adc090b2572f"

    response = client.post(
        "/transactions/",
        json={
            "customer_id": customer_id,
            "total_amount": 750.00,
            "transaction_date": datetime.now().isoformat(),
            "status": "pending",
            "note": "Day 7 automated test",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["customer_id"] == customer_id
    assert data["total_amount"] == 750
    assert data["status"] == "pending"
    assert data["note"] == "Day 7 automated test"
    assert "id" in data
    assert "created_at" in data


def test_create_transaction_invalid_amount():
    customer_id = "806119c5-1aa6-45c8-9ace-adc090b2572f"

    response = client.post(
        "/transactions/",
        json={
            "customer_id": customer_id,
            "total_amount": 0,
            "transaction_date": datetime.now().isoformat(),
            "status": "pending",
            "note": "Invalid amount test",
        },
    )

    assert response.status_code == 422


def test_create_transaction_future_date():
    customer_id = "806119c5-1aa6-45c8-9ace-adc090b2572f"

    response = client.post(
        "/transactions/",
        json={
            "customer_id": customer_id,
            "total_amount": 500.00,
            "transaction_date": "2030-01-01T12:00:00",
            "status": "pending",
            "note": "Future date test",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Transaction date cannot be in the future"


def test_get_transaction_by_id():
    customer_id = "806119c5-1aa6-45c8-9ace-adc090b2572f"

    create_response = client.post(
        "/transactions/",
        json={
            "customer_id": customer_id,
            "total_amount": 600.00,
            "transaction_date": datetime.now().isoformat(),
            "status": "pending",
            "note": "Get by ID test",
        },
    )

    assert create_response.status_code == 201

    transaction_id = create_response.json()["id"]

    response = client.get(
        f"/transactions/{transaction_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == transaction_id
    assert data["customer_id"] == customer_id
    assert data["total_amount"] == 600


def test_get_transaction_by_invalid_id():
    response = client.get(
        f"/transactions/{uuid4()}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"


def test_get_transactions_by_customer():
    customer_id = "806119c5-1aa6-45c8-9ace-adc090b2572f"

    response = client.get(
        "/transactions/",
        params={"customer_id": customer_id},
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) >= 1

    for transaction in data:
        assert transaction["customer_id"] == customer_id


def test_get_transactions_invalid_customer():
    response = client.get(
        "/transactions/",
        params={"customer_id": str(uuid4())},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"