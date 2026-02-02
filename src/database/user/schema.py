from pydantic import BaseModel, Field, EmailStr
from datetime import datetime


class User(BaseModel):
    id: str = Field(alias="_id")
    email: EmailStr
    active: bool = True
    is_deleted: bool = False
    created_at: datetime
