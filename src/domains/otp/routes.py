from fastapi import APIRouter
from loguru import logger

from src.domains.otp.models import SendOTPRequest, VerifyOTPRequest


router = APIRouter(
    prefix="/otp",
    tags=["OTP"],
)

@router.post("/send")
async def send_otp(
    payload: SendOTPRequest,
):
    ...

@router.post("/verify")
async def verify_otp(
    payload: VerifyOTPRequest,
):
    ...