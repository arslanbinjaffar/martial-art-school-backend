from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime, timedelta, timezone
import random
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.core.security import get_password_hash
from app.models.otp import OTP
from app.models.user import User
from app.schemas.auth import GenerateOtpRequest, VerifyOtpRequest, ResetPasswordRequest

router = APIRouter()

@router.post("/otp/generate")
async def generate_otp(payload: GenerateOtpRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    destination = payload.destination or payload.emailAddress or payload.phoneNumber
    if not destination:
        return error_response("Destination (email/phone) is required", code=400)
    
    # Generate 4-6 digit OTP
    otp_code = str(random.randint(100000, 999999))
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    
    otp_record = OTP(
        destination=str(destination),
        otpCode=otp_code,
        useCase=payload.useCase or "REGISTRATION",
        expiresAt=expires_at,
        isVerified=False
    )
    db.add(otp_record)
    await db.commit()
    
    # In production, send via SendGrid / Twilio. For local/dev/testing, return or log.
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={"destination": destination, "otpCode": otp_code, "expiresIn": "10 minutes"},
        message="OTP generated and sent successfully",
        exec_time=exec_time
    )

@router.post("/otp/verifyOTP")
@router.post("/verifyOTP")
async def verify_otp(payload: VerifyOtpRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    destination = payload.destination or payload.emailAddress or payload.phoneNumber
    if not destination or not payload.otpCode:
        return error_response("Destination and OTP code are required", code=400)
    
    stmt = select(OTP).where(
        OTP.destination == str(destination),
        OTP.otpCode == str(payload.otpCode),
        OTP.isVerified == False
    ).order_by(OTP.id.desc())
    
    res = await db.execute(stmt)
    otp_record = res.scalar_one_or_none()
    
    if not otp_record:
        return error_response("Invalid OTP code", code=400)
    
    # Check expiry
    # Fix timezone-aware/naive comparison
    current_time = datetime.now(timezone.utc)
    if otp_record.expiresAt.tzinfo is None:
        otp_expires = otp_record.expiresAt.replace(tzinfo=timezone.utc)
    else:
        otp_expires = otp_record.expiresAt
        
    if current_time > otp_expires:
        return error_response("OTP has expired. Please request a new one", code=400)
    
    otp_record.isVerified = True
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={"verified": True, "destination": destination},
        message="OTP Verified Successfully",
        exec_time=exec_time
    )

@router.post("/user/resetPassword")
@router.post("/resetPassword")
async def reset_password(payload: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    destination = payload.destination or payload.emailAddress
    if not destination or not payload.newPassword:
        return error_response("Email/destination and new password are required", code=400)
    
    stmt = select(User).where(User.emailAddress == str(destination), User.isDeleted == False)
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    
    if not user:
        return error_response("User not found", code=404)
    
    user.passwordHash = get_password_hash(payload.newPassword)
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={"id": user.id},
        message="Password has been reset successfully. You can now login with your new password",
        exec_time=exec_time
    )
