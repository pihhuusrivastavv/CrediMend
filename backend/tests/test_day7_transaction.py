
from datetime import datetime
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_current_supabase_user
from app.models.user import User
from app.repositories import user as user_repository


class FakeSupabaseUser:
    id = "00000000-0000-0000-0000-000000000001"
    email = "test@example.com"


app.dependency_overrides[get_current_supabase_user] = (
    lambda: FakeSupabaseUser()
)

client = TestClient(app)


def fake_get_user_by_supabase_id(db, supabase_user_id):
    return db.get(
    User,
    UUID("ab8852f5-1cb8-4b67-8dfb-545658f6a743"),
)


user_repository.get_user_by_supabase_id = fake_get_user_by_supabase_id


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

def test_get_shop_transaction_history():
    response = client.get(
        "/transactions/history",
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    for transaction in data:
        assert "id" in transaction
        assert "customer_id" in transaction
        assert "total_amount" in transaction
        assert "transaction_date" in transaction
        assert "status" in transaction



def test_get_transactions_by_customer_from_another_shop():
    other_shop_customer_id = "326d4c86-b88b-4098-8e1b-d1544ea1bce8"

    response = client.get(
        "/transactions/",
        params={"customer_id": other_shop_customer_id},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"


def test_get_transactions_by_customer_with_no_transactions():
    customer_id = "7b9015b7-f6a0-4965-a06a-58dcf3859463"

    response = client.get(
        "/transactions/",
        params={"customer_id": customer_id},
    )

    assert response.status_code == 200
    assert response.json() == []
