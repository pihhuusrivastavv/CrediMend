import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.user import User


def create_user(
    db: Session,
    name: str,
    phone: str,
    email: str | None = None
):
    user = User(
        name=name,
        phone=phone,
        email=email,
        created_at=datetime.now()
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_user_by_id(
    db: Session,
    user_id: uuid.UUID
):
    return db.get(User, user_id)


def get_user_by_email(
    db: Session,
    email: str
):
    return (
        db.query(User)
        .filter(User.email == email)
        .first()
    )


def get_user_by_supabase_id(
    db: Session,
    supabase_user_id: uuid.UUID
):
    return (
        db.query(User)
        .filter(User.supabase_user_id == supabase_user_id)
        .first()
    )