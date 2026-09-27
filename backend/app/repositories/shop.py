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

