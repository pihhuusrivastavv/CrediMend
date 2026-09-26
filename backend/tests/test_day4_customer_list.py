from datetime import datetime

from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.user import User
from app.models.shop import Shop
from app.repositories.customer import (
    create_customer,
    get_customers_by_shop,
)


def test_get_customers_by_shop():
    session = Session(engine)

    try:
        user = User(
            name="Day4 List User",
            phone="9999999996",
            email="day4-list@example.com",
            created_at=datetime.now(),
        )

        shop = Shop(
            name="Day4 List Shop",
            phone="8888888886",
            address="Day4 List Address",
            created_at=datetime.now(),
        )

        shop.owner = user

        session.add(user)
        session.add(shop)
        session.flush()

        customer_one = create_customer(
            db=session,
            shop_id=shop.id,
            name="Customer One",
            phone="7777777771",
            address="Address One",
        )

        customer_two = create_customer(
            db=session,
            shop_id=shop.id,
            name="Customer Two",
            phone="7777777772",
            address="Address Two",
        )

        customers = get_customers_by_shop(
            db=session,
            shop_id=shop.id,
        )

        assert len(customers) == 2
        assert customer_one in customers
        assert customer_two in customers

    finally:
        session.rollback()
        session.close()