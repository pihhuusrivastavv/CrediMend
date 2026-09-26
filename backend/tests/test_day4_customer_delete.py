import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.user import User
from app.models.shop import Shop
from app.repositories.customer import (
    create_customer,
    delete_customer,
    get_customer_by_id,
)


def test_delete_customer():
    session = Session(engine)

    try:
        user = User(
            name="Day4 Delete User",
            phone="9999999994",
            email="day4-delete@example.com",
            created_at=datetime.now(),
        )

        shop = Shop(
            name="Day4 Delete Shop",
            phone="8888888884",
            address="Day4 Delete Address",
            created_at=datetime.now(),
        )

        shop.owner = user

        session.add(user)
        session.add(shop)
        session.flush()

        customer = create_customer(
            db=session,
            shop_id=shop.id,
            name="Delete Test Customer",
            phone="7777777774",
            address="Delete Address",
        )

        deleted_customer = delete_customer(
            db=session,
            customer_id=customer.id,
        )

        assert deleted_customer is not None
        assert deleted_customer.id == customer.id

        found_customer = get_customer_by_id(
            db=session,
            customer_id=customer.id,
        )

        assert found_customer is None

    finally:
        session.rollback()
        session.close()


def test_delete_customer_missing_id():
    session = Session(engine)

    try:
        missing_customer_id = uuid.uuid4()

        deleted_customer = delete_customer(
            db=session,
            customer_id=missing_customer_id,
        )

        assert deleted_customer is None

    finally:
        session.rollback()
        session.close()