import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.user import User
from app.models.shop import Shop
from app.repositories.customer import (
    create_customer,
    update_customer,
)


def test_update_customer():
    session = Session(engine)

    try:
        user = User(
            name="Day4 Update User",
            phone="9999999995",
            email="day4-update@example.com",
            created_at=datetime.now(),
        )

        shop = Shop(
            name="Day4 Update Shop",
            phone="8888888885",
            address="Day4 Update Address",
            created_at=datetime.now(),
        )

        shop.owner = user

        session.add(user)
        session.add(shop)
        session.flush()

        customer = create_customer(
            db=session,
            shop_id=shop.id,
            name="Old Customer Name",
            phone="7777777775",
            address="Old Address",
        )

        updated_customer = update_customer(
            db=session,
            customer_id=customer.id,
            name="Updated Customer Name",
            phone="6666666666",
            address="Updated Address",
        )

        assert updated_customer is not None
        assert updated_customer.id == customer.id
        assert updated_customer.shop_id == shop.id
        assert updated_customer.name == "Updated Customer Name"
        assert updated_customer.phone == "6666666666"
        assert updated_customer.address == "Updated Address"

    finally:
        session.rollback()
        session.close()

def test_update_customer_missing_id():
    session = Session(engine)

    try:
        missing_customer_id = uuid.uuid4()

        updated_customer = update_customer(
            db=session,
            customer_id=missing_customer_id,
            name="Updated Name",
            phone="6666666666",
            address="Updated Address",
        )

        assert updated_customer is None

    finally:
        session.rollback()
        session.close()