from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class PasswordCredential(BaseModel):
    user_id: str
    password_hash: str
    password_algo: str = "bcrypt"
    last_rotated_at: datetime
    disabled_at: Optional[datetime] = None
