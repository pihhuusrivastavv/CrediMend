from datetime import datetime

from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.user import User
from app.models.shop import Shop
from app.repositories.customer import create_customer, get_customer_by_id


def test_get_customer_by_id():
    session = Session(engine)

    try:
        user = User(
            name="Day4 Read User",
            phone="9999999997",
            email="day4-read@example.com",
            created_at=datetime.now(),
        )

        shop = Shop(
            name="Day4 Read Shop",
            phone="8888888887",
            address="Day4 Read Address",
            created_at=datetime.now(),
        )

        shop.owner = user

        session.add(user)
        session.add(shop)
        session.flush()

        customer = create_customer(
            db=session,
            shop_id=shop.id,
            name="Read Test Customer",
            phone="7777777777",
            address="Read Customer Address",
        )

        found_customer = get_customer_by_id(
            db=session,
            customer_id=customer.id,
        )

        assert found_customer is not None
        assert found_customer.id == customer.id
        assert found_customer.shop_id == shop.id
        assert found_customer.name == "Read Test Customer"
        assert found_customer.phone == "7777777777"
        assert found_customer.address == "Read Customer Address"

    finally:
        session.rollback()
        session.close()