from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class ClassSession(Base):
    __tablename__ = "class_sessions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    school_id = Column(Integer, ForeignKey("schools.id", ondelete="CASCADE"), nullable=True, index=True)
    branch_id = Column(Integer, ForeignKey("branches.id", ondelete="CASCADE"), nullable=True, index=True)
    instructor_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    instructor_name = Column(String(255), default="Master Rodrigo Silva")
    title = Column(String(255), nullable=False)
    discipline = Column(String(50), nullable=False)  # BJJ, MUAY_THAI, KARATE, TAEKWONDO, BOXING
    level = Column(String(50), default="All Levels")
    days_of_week = Column(String(100), default="Mon, Wed, Fri")
    start_time = Column(String(30), default="07:00 AM")
    end_time = Column(String(30), default="08:30 AM")
    room_location = Column(String(100), default="Main Dojo - Mat A")
    max_capacity = Column(Integer, default=20)
    tag_color = Column(String(20), default="#3b82f6")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    bookings = relationship("ClassBooking", back_populates="class_session", cascade="all, delete-orphan")
    attendance_records = relationship("AttendanceRecord", back_populates="class_session")


class ClassBooking(Base):
    __tablename__ = "class_bookings"

    id = Column(String(50), primary_key=True, index=True)  # e.g., BK-8021
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    class_id = Column(Integer, ForeignKey("class_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    booking_date = Column(String(50), nullable=False)
    status = Column(String(30), default="CONFIRMED")  # CONFIRMED, CANCELLED, COMPLETED
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    class_session = relationship("ClassSession", back_populates="bookings")


class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    class_id = Column(Integer, ForeignKey("class_sessions.id", ondelete="SET NULL"), nullable=True)
    branch_id = Column(Integer, ForeignKey("branches.id", ondelete="SET NULL"), nullable=True)
    check_in_time = Column(DateTime, default=datetime.utcnow)
    method = Column(String(30), default="QR_SCAN")  # QR_SCAN, MANUAL_ADMIN, KIOSK
    verified_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    user = relationship("User", foreign_keys=[user_id])
    class_session = relationship("ClassSession", back_populates="attendance_records")
