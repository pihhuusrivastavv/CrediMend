import uuid

from sqlalchemy.orm import Session

from app.repositories.shop import (
    get_shop_by_owner_id,
    create_shop,
)

def get_shop_for_user(
    db: Session,
    owner_id: uuid.UUID
):
    return get_shop_by_owner_id(
        db=db,
        owner_id=owner_id
    )

def create_shop_for_user(
    db: Session,
    owner_id: uuid.UUID,
    name: str,
    phone: str | None = None,
    address: str | None = None
):
    return create_shop(
        db=db,
        owner_id=owner_id,
        name=name,
        phone=phone,
        address=address
    )