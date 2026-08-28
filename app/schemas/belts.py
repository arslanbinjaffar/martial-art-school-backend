from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class StudentBeltProgressResponse(BaseModel):
    model_config = ConfigDict(extra="allow")
    discipline: str
    current_belt: str
    stripes: int
    total_classes_attended: int
    required_classes_for_exam: int
    exam_eligible: bool
    next_belt: str
    certificate_no: Optional[str] = None
    instructor_notes: Optional[str] = None

class PromoteStudentRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    user_id: int
    discipline: str
    new_belt: str
    stripes: Optional[int] = 0
    certificate_no: Optional[str] = None
    notes: Optional[str] = None

class SubAccountCreate(BaseModel):
    model_config = ConfigDict(extra="allow")
    first_name: str
    last_name: str
    relationship_type: Optional[str] = "Child"
    discipline: Optional[str] = "Karate"
    belt_rank: Optional[str] = "White Belt"
    date_of_birth: Optional[str] = None
    emergency_phone: Optional[str] = None

class SubAccountResponse(BaseModel):
    model_config = ConfigDict(extra="allow", from_attributes=True)
    id: int
    first_name: str
    last_name: str
    relationship_type: str
    discipline: str
    belt_rank: str
    date_of_birth: Optional[str]
    emergency_phone: Optional[str]

class ChangePasswordRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    current_password: str
    new_password: str

class QrCheckInRequest(BaseModel):
    model_config = ConfigDict(extra="allow")
    qr_token: str
    branch_id: Optional[int] = 1
