from pydantic import BaseModel


class ShopProfileCreate(BaseModel):
    name: str
    phone: str | None = None
    address: str | None = None


class ShopProfileResponse(BaseModel):
    id: str
    owner_id: str
    name: str
    phone: str | None = None
    address: str | None = None