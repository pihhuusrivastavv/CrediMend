from pydantic import BaseModel


class UserCreate(BaseModel):
    name: str
    phone: str
    email: str | None = None


class UserResponse(BaseModel):
    id: str
    name: str
    phone: str
    email: str | None = None
