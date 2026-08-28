from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class ClassSessionCreate(BaseModel):
    model_config = ConfigDict(extra="allow")
    title: str
    discipline: str
    level: Optional[str] = "All Levels"
    instructor_name: Optional[str] = "Master Rodrigo Silva"
    days_of_week: Optional[str] = "Mon, Wed, Fri"
    start_time: Optional[str] = "07:00 AM"
    end_time: Optional[str] = "08:30 AM"
    room_location: Optional[str] = "Main Dojo - Mat A"
    max_capacity: Optional[int] = 20
    tag_color: Optional[str] = "#3b82f6"
    branch_id: Optional[int] = None
    school_id: Optional[int] = None

class ClassSessionResponse(BaseModel):
    model_config = ConfigDict(extra="allow", from_attributes=True)
    id: int
    title: str
    discipline: str
    level: str
    instructor_name: str
    days_of_week: str
    start_time: str
    end_time: str
    room_location: str
    max_capacity: int
    enrolled_count: Optional[int] = 0
    tag_color: str
    is_active: bool

class BookClassRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    class_id: int
    booking_date: Optional[str] = "Today"

class CancelBookingRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    booking_id: str

class BookingResponse(BaseModel):
    model_config = ConfigDict(extra="allow", from_attributes=True)
    id: str
    class_id: int
    class_title: str
    instructor: str
    date_time: str
    location: str
    status: str
    belt_level: str
