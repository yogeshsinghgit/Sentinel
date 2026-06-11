from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class TokenMetadata(BaseModel):
    jti: str # jwt id
    token_type: str  # access | refresh
    user_id: str
    expires_at: datetime
    revoked_at: Optional[datetime] = None
