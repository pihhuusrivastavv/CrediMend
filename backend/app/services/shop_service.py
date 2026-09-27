import uuid

from sqlalchemy.orm import Session

from app.repositories.shop import get_shop_by_owner_id


def get_shop_for_user(
    db: Session,
    owner_id: uuid.UUID
):
    return get_shop_by_owner_id(
        db=db,
        owner_id=owner_id
    )