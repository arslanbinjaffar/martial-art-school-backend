from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class Branch(Base):
    __tablename__ = "branches"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    schoolId = Column(Integer, ForeignKey("schools.id"), nullable=False, index=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=True)
    branchName = Column(String(255), nullable=False)
    branchType = Column(String(100), nullable=True)
    address = Column(String(255), nullable=True)
    phoneNumber = Column(String(50), nullable=True)
    belts = Column(Boolean, default=True)
    activities = Column(Text, nullable=True)
    facilities = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    
    # Branch Payment Keys
    stripePublicKey = Column(String(255), nullable=True)
    stripeSecretKey = Column(String(255), nullable=True)
    gclAccessToken = Column(String(255), nullable=True)
    gclClientId = Column(String(255), nullable=True)
    gclWebHook = Column(String(255), nullable=True)
    gclClientSecret = Column(String(255), nullable=True)
    
    schoolStripeMethod = Column(String(50), nullable=True)
    schoolGclMethod = Column(String(50), nullable=True)
    
    status = Column(Integer, default=1)
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
    updatedDateTime = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
