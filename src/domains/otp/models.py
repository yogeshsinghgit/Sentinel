from pydantic import BaseModel, EmailStr, field_validator, model_validator
from typing import Optional
from src.common.config.constants import OTPChannel, OTPPurpose


class SendOTPRequest(BaseModel):
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    country_code: Optional[str] = None
    purpose: OTPPurpose
    channel: OTPChannel = OTPChannel.EMAIL

    @field_validator("email", mode="after")
    def validate_email(cls, v):
        if v and not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", v):
            raise ValueError("Invalid email address")
        return v
    
    @model_validator(mode="after")
    def verify_channel(self):
        if self.channel == OTPChannel.EMAIL:
            if not self.email:
                raise ValueError("Email is required for email channel")
        elif self.channel == OTPChannel.SMS:
            if not self.phone_number or not self.country_code:
                raise ValueError("Phone number and country code are required for SMS channel")
        elif self.channel == OTPChannel.WHATSAPP:
            if not self.phone_number or not self.country_code:
                raise ValueError("Phone number and country code are required for WhatsApp channel")
        return self



class VerifyOTPRequest(BaseModel):
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    country_code: Optional[str] = None
    otp: str
    purpose: OTPPurpose