import uuid

from sqlalchemy.orm import Session

from app.models.shop import Shop


def get_shop_by_owner_id(
    db: Session,
    owner_id: uuid.UUID
):
    return (
        db.query(Shop)
        .filter(Shop.owner_id == owner_id)
        .first()
    )

def create_shop(
    db: Session,
    owner_id: uuid.UUID,
    name: str,
    phone: str | None = None,
    address: str | None = None
):
    from datetime import datetime

    shop = Shop(
        owner_id=owner_id,
        name=name,
        phone=phone,
        address=address,
        created_at=datetime.now()
    )

    db.add(shop)
    db.commit()
    db.refresh(shop)

    return shop