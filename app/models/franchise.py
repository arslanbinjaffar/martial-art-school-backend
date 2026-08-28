from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class Franchise(Base):
    __tablename__ = "franchises"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    schoolId = Column(Integer, ForeignKey("schools.id"), nullable=False, index=True)
    ownerId = Column(Integer, ForeignKey("users.id"), nullable=True)
    franchiseName = Column(String(255), nullable=False)
    franchiseType = Column(String(100), nullable=True)
    address = Column(String(255), nullable=True)
    phoneNumber = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    
    # Financial terms
    royaltyPercentage = Column(String(20), nullable=True, default="10%")
    status = Column(Integer, default=1)
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
    updatedDateTime = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
