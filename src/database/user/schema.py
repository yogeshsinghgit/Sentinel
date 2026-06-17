from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Optional


class User(BaseModel):
    id: str = Field(alias="_id")
    email: EmailStr
    tenant_id: Optional[str] = None
    active: bool = True
    is_deleted: bool = False
    created_at: datetime

