from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class School(Base):
    __tablename__ = "schools"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    businessName = Column(String(255), nullable=False)
    businessType = Column(String(100), nullable=True)
    address = Column(String(255), nullable=True)
    phoneNumber = Column(String(50), nullable=True)
    belts = Column(Boolean, default=True)
    languageId = Column(String(20), default="en")
    currencyId = Column(String(20), default="USD")
    activities = Column(Text, nullable=True)  # Comma-separated or JSON string
    facilities = Column(Text, nullable=True)  # Comma-separated or JSON string
    description = Column(Text, nullable=True)
    
    # Media
    bannerPicture = Column(Text, nullable=True)
    profilePicture = Column(Text, nullable=True)
    
    # Payment Gateway Credentials
    stripePublicKey = Column(String(255), nullable=True)
    stripeSecretKey = Column(String(255), nullable=True)
    gclAccessToken = Column(String(255), nullable=True)
    gclClientId = Column(String(255), nullable=True)
    gclWebHook = Column(String(255), nullable=True)
    gclClientSecret = Column(String(255), nullable=True)
    
    schoolStripeMethod = Column(String(50), nullable=True)
    schoolGclMethod = Column(String(50), nullable=True)
    
    status = Column(Integer, default=1)  # 1: Active, 0: Inactive
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
    updatedDateTime = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
