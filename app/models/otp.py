from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class OTP(Base):
    __tablename__ = "otps"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    destination = Column(String(255), index=True, nullable=False)  # email or phone number
    otpCode = Column(String(10), nullable=False)
    useCase = Column(String(50), nullable=False)  # REGISTRATION, FORGETPASSWORD, BECOME_PROFESSIONAL
    isVerified = Column(Boolean, default=False)
    expiresAt = Column(DateTime(timezone=True), nullable=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
