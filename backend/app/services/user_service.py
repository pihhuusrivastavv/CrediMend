import uuid

from sqlalchemy.orm import Session

from app.repositories.user import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    get_user_by_supabase_id,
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

def get_user_by_supabase_user_id(
    db: Session,
    supabase_user_id: uuid.UUID
):
    return get_user_by_supabase_id(
        db=db,
        supabase_user_id=supabase_user_id
    )

def link_supabase_user(
    db: Session,
    user_id: uuid.UUID,
    supabase_user_id: uuid.UUID
):
    existing_user = get_user_by_supabase_user_id(
        db=db,
        supabase_user_id=supabase_user_id
    )

    if existing_user is not None and existing_user.id != user_id:
        return None

    user = get_user_by_id(
        db=db,
        user_id=user_id
    )

    if user is None:
        return None

    user.supabase_user_id = supabase_user_id

    db.commit()
    db.refresh(user)

    return user