from pydantic import BaseModel, EmailStr
from typing import Optional, Union, Any

class UpdateUserRequest(BaseModel):
    userId: Optional[Union[int, str]] = None
    id: Optional[Union[int, str]] = None
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    emailAddress: Optional[EmailStr] = None
    phoneNumber: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    profilePictureURL: Optional[str] = None

class UpdateUserStatusRequest(BaseModel):
    userId: Union[int, str]
    statusId: int
    statusName: Optional[str] = None

class BecomeProfessionalRequest(BaseModel):
    userId: Optional[Union[int, str]] = None
    professionTypeId: Optional[int] = 1
    businessName: str
    address: Optional[str] = None
    businessStartedDate: Optional[str] = None
    businessRegisterNumber: Optional[str] = None
    businessRegisterDocURL: Optional[str] = None
    idProfileDocURL: Optional[str] = None
    bannerImage: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
