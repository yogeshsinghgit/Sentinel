from loguru import logger

from src.common.config.constants import OTPChannel, OTPPurpose
from src.common.config.settings import get_settings
from src.domains.otp.models import SendOTPRequest, VerifyOTPRequest


settings = get_settings()

class OTPService:

    @staticmethod
    async def send_otp(request: SendOTPRequest):
        pass

    

    @staticmethod
    async def verify_otp(request: VerifyOTPRequest):
        pass