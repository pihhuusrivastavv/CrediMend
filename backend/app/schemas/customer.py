from pydantic import BaseModel


class CustomerCreate(BaseModel):
    name: str
    phone: str
    address: str | None = None


class CustomerUpdate(BaseModel):
    name: str
    phone: str
    address: str | None = None


class CustomerResponse(BaseModel):
    id: str
    shop_id: str
    name: str
    phone: str
    address: str | None = None