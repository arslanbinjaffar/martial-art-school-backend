from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class StudentBeltHistory(Base):
    __tablename__ = "student_belt_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    discipline = Column(String(50), default="Brazilian Jiu-Jitsu")
    belt_rank = Column(String(50), default="Blue Belt")
    stripes = Column(Integer, default=2)
    awarded_by = Column(String(100), default="Grandmaster Rodrigo Silva")
    awarded_date = Column(DateTime, default=datetime.utcnow)
    certificate_no = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)

    user = relationship("User")


class SubAccount(Base):
    __tablename__ = "sub_accounts"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    parent_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    relationship_type = Column(String(50), default="Child")  # Child, Spouse, Dependent
    discipline = Column(String(50), default="Karate")
    belt_rank = Column(String(50), default="White Belt")
    date_of_birth = Column(String(50), nullable=True)
    emergency_phone = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    parent_user = relationship("User")
