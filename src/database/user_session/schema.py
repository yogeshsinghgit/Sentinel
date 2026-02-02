from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class UserSession(BaseModel):
    user_id: str
    tenant_id: Optional[str]
    app_key: str

    access_token_jti: str
    refresh_token_jti: str

    expires_at: datetime
    revoked_at: Optional[datetime] = None
    last_activity_at: datetime
