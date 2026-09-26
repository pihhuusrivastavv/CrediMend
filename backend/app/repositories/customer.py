import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.customer import Customer


def create_customer(
    db: Session,
    shop_id: uuid.UUID,
    name: str,
    phone: str,
    address: str | None = None
):
    customer = Customer(
        shop_id=shop_id,
        name=name,
        phone=phone,
        address=address,
        created_at=datetime.now()
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer

def get_customer_by_id(
    db: Session,
    customer_id: uuid.UUID
):
    return db.get(Customer, customer_id)

def get_customers_by_shop(
    db: Session,
    shop_id: uuid.UUID
):
    return (
        db.query(Customer)
        .filter(Customer.shop_id == shop_id)
        .all()
    )

def update_customer(
    db: Session,
    customer_id: uuid.UUID,
    name: str,
    phone: str,
    address: str | None = None
):
    customer = db.get(Customer, customer_id)

    if customer is None:
        return None

    customer.name = name
    customer.phone = phone
    customer.address = address

    db.commit()
    db.refresh(customer)

    return customer

def delete_customer(
    db: Session,
    customer_id: uuid.UUID
):
    customer = db.get(Customer, customer_id)

    if customer is None:
        return None

    if customer.transactions:
        return "has_transactions"

    db.delete(customer)
    db.commit()

    return customer