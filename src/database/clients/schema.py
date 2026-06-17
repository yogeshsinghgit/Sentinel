from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import List


class Client(BaseModel):
    id: str = Field(alias="_id")
    name: str
    email: EmailStr
    subscription_tier: str = "free"  # "free" or "paid"
    user_limit: int = 10  # 10 for free, 100 for paid
    client_secret: str
    allowed_redirect_uris: list[str] = []
    active: bool = True
    is_deleted: bool = False
    created_at: datetime


class ClientProfile(BaseModel):
    name: str
    logo: str
    address: str


