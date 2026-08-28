from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    newsFeedId = Column(Integer, nullable=True, index=True)
    description = Column(Text, nullable=True)
    postLayout = Column(Integer, default=1)
    imagesURLS = Column(Text, nullable=True)  # JSON encoded list of image URLs
    videosURLS = Column(Text, nullable=True)  # Single or JSON list of video URLs
    
    # Location
    address = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    postStatusId = Column(Integer, default=1)  # 1: Active, 0: Inactive
    isEdited = Column(Boolean, default=False)
    turnOffCommenting = Column(Boolean, default=False)
    hideLikesAndViewsCounts = Column(Boolean, default=False)
    
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
    updatedDateTime = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

class Story(Base):
    __tablename__ = "stories"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    newsFeedId = Column(Integer, nullable=True, index=True)
    storyText = Column(Text, nullable=True)
    imagesURLS = Column(Text, nullable=True)
    videosURLS = Column(Text, nullable=True)
    
    address = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    
    statusId = Column(Integer, default=1)
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
    expiresAt = Column(DateTime(timezone=True), nullable=True)

class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    newsFeedId = Column(Integer, nullable=False, index=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    parentCommentId = Column(Integer, nullable=True, index=True)  # For nested replies
    comment = Column(Text, nullable=False)
    
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
    updatedDateTime = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

class Like(Base):
    __tablename__ = "likes"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    newsFeedId = Column(Integer, nullable=False, index=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())

class Follow(Base):
    __tablename__ = "follows"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    followerId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    followingId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
