from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    firstName = Column(String(100), nullable=False)
    lastName = Column(String(100), nullable=False)
    userName = Column(String(100), unique=True, index=True, nullable=True)
    emailAddress = Column(String(255), unique=True, index=True, nullable=False)
    phoneNumber = Column(String(50), nullable=True)
    countryCode = Column(String(10), nullable=True, default="+1")
    countryName = Column(String(100), nullable=True, default="United States")
    passwordHash = Column(String(255), nullable=True)
    secretId = Column(String(100), nullable=True)
    profilePictureURL = Column(Text, nullable=True)
    roleId = Column(Integer, default=1)  # 1: User/Student, 2: School Owner, 3: Instructor, 9: Admin
    userStatusId = Column(Integer, default=1)  # 1: Active, 2: Pending, 3: Suspended
    userStatusName = Column(String(50), default="Active")
    channel = Column(String(50), default="Web")
    
    # Location
    address = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    stripeCustomerId = Column(String(100), nullable=True)
    
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
    updatedDateTime = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    deletedDateTime = Column(DateTime(timezone=True), nullable=True)
