from sqlalchemy import Column, Integer, String, Boolean, Text
from app.core.database import Base

class Activity(Base):
    __tablename__ = "activities"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    en = Column(String(100), nullable=False)
    es = Column(String(100), nullable=False)
    pt = Column(String(100), nullable=False)
    ar = Column(String(100), nullable=False)
    ur = Column(String(100), nullable=False)

class Facility(Base):
    __tablename__ = "facilities"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    en = Column(String(100), nullable=False)
    es = Column(String(100), nullable=False)
    pt = Column(String(100), nullable=False)
    ar = Column(String(100), nullable=False)
    ur = Column(String(100), nullable=False)

class ScreenTranslationModel(Base):
    __tablename__ = "screen_translations"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    screenName = Column(String(100), nullable=False, index=True)
    labelKey = Column(String(100), nullable=False)
    en = Column(Text, nullable=False)
    es = Column(Text, nullable=False)
    pt = Column(Text, nullable=False)
    ar = Column(Text, nullable=False)
    ur = Column(Text, nullable=False)
