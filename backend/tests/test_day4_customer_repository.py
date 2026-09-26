from datetime import datetime

from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.user import User
from app.models.shop import Shop
from app.repositories.customer import create_customer


def test_create_customer():
    session = Session(engine)

    try:
        user = User(
            name="Day4 Test User",
            phone="9999999998",
            email="day4-test@example.com",
            created_at=datetime.now(),
        )

        shop = Shop(
            name="Day4 Test Shop",
            phone="8888888888",
            address="Day4 Test Address",
            created_at=datetime.now(),
        )

        shop.owner = user

        session.add(user)
        session.add(shop)
        session.flush()

        customer = create_customer(
            db=session,
            shop_id=shop.id,
            name="Day4 Test Customer",
            phone="7777777777",
            address="Customer Address",
        )

        assert customer.id is not None
        assert customer.shop_id == shop.id
        assert customer.name == "Day4 Test Customer"
        assert customer.phone == "7777777777"
        assert customer.address == "Customer Address"
        assert customer.created_at is not None

    finally:
        session.rollback()
        session.close()