from datetime import datetime

from sqlalchemy.orm import Session

from app.core.database import engine
from app.models.user import User
from app.models.shop import Shop


def test_shop_profile_owner_flow():
    session = Session(engine)

    try:
        user = User(
            name="Day3 Test User",
            phone="9999999999",
            email="day3-test@example.com",
            created_at=datetime.now(),
        )

        shop = Shop(
            name="Day3 Test Shop",
            phone="8888888888",
            address="Test Address",
            created_at=datetime.now(),
        )

        shop.owner = user

        session.add(user)
        session.add(shop)
        session.flush()

        assert user.id is not None
        assert shop.id is not None
        assert shop.owner_id == user.id

    finally:
        session.rollback()
        session.close()