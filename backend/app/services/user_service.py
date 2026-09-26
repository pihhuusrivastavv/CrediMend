import uuid

from sqlalchemy.orm import Session

from app.repositories.user import (
    create_user,
    get_user_by_email,
    get_user_by_id,
)


def create_user_profile(
    db: Session,
    name: str,
    phone: str,
    email: str | None = None
):
    return create_user(
        db=db,
        name=name,
        phone=phone,
        email=email
    )


def get_user_profile(
    db: Session,
    user_id: uuid.UUID
):
    return get_user_by_id(
        db=db,
        user_id=user_id
    )


def get_user_by_email_address(
    db: Session,
    email: str
):
    return get_user_by_email(
        db=db,
        email=email
    )
