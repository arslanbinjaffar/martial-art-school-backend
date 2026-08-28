from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class Professional(Base):
    __tablename__ = "professionals"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    userId = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    professionTypeId = Column(Integer, default=1)
    businessName = Column(String(255), nullable=False)
    address = Column(String(255), nullable=True)
    businessStartedDate = Column(String(50), nullable=True)
    businessRegisterNumber = Column(String(100), nullable=True)
    businessRegisterDocURL = Column(Text, nullable=True)
    idProfileDocURL = Column(Text, nullable=True)
    bannerImage = Column(Text, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    professionalStatusId = Column(Integer, default=1)
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
    updatedDateTime = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
