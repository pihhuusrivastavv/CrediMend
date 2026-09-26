import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.customer import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse
)
from app.repositories.customer import (
    create_customer,
    get_customer_by_id,
    get_customers_by_shop,
    update_customer,
    delete_customer
)

router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


@router.post("/", response_model=CustomerResponse)
def create_customer_api(
    customer_data: CustomerCreate,
    shop_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    customer = create_customer(
        db=db,
        shop_id=shop_id,
        name=customer_data.name,
        phone=customer_data.phone,
        address=customer_data.address,
    )

    return CustomerResponse(
        id=str(customer.id),
        shop_id=str(customer.shop_id),
        name=customer.name,
        phone=customer.phone,
        address=customer.address,
    )

@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer_api(
    customer_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    customer = get_customer_by_id(
        db=db,
        customer_id=customer_id,
    )

    if customer is None:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return CustomerResponse(
        id=str(customer.id),
        shop_id=str(customer.shop_id),
        name=customer.name,
        phone=customer.phone,
        address=customer.address,
    )

@router.get("/", response_model=list[CustomerResponse])
def get_customers_api(
    shop_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    customers = get_customers_by_shop(
        db=db,
        shop_id=shop_id,
    )

    return [
        CustomerResponse(
            id=str(customer.id),
            shop_id=str(customer.shop_id),
            name=customer.name,
            phone=customer.phone,
            address=customer.address,
        )
        for customer in customers
    ]

@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer_api(
    customer_id: uuid.UUID,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db)
):
    customer = update_customer(
        db=db,
        customer_id=customer_id,
        name=customer_data.name,
        phone=customer_data.phone,
        address=customer_data.address,
    )

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return CustomerResponse(
        id=str(customer.id),
        shop_id=str(customer.shop_id),
        name=customer.name,
        phone=customer.phone,
        address=customer.address,
    )

@router.delete("/{customer_id}", response_model=CustomerResponse)
def delete_customer_api(
    customer_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    customer = delete_customer(
        db=db,
        customer_id=customer_id,
    )

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    if customer == "has_transactions":
        raise HTTPException(
            status_code=400,
            detail="Customer cannot be deleted because transaction history exists"
        )

    return CustomerResponse(
        id=str(customer.id),
        shop_id=str(customer.shop_id),
        name=customer.name,
        phone=customer.phone,
        address=customer.address,
    )