from pydantic import BaseModel
from typing import Optional, List, Union

class CreateSchoolRequest(BaseModel):
    userId: Optional[Union[int, str]] = None
    schoolId: Optional[Union[int, str]] = None
    businessName: str
    businessType: Optional[str] = None
    address: Optional[str] = None
    phoneNumber: Optional[str] = None
    belts: Optional[bool] = True
    languageId: Optional[str] = "en"
    currencyId: Optional[str] = "USD"
    activities: Optional[str] = None
    facilities: Optional[str] = None
    description: Optional[str] = None
    stripePublicKey: Optional[str] = None
    stripeSecretKey: Optional[str] = None
    gclAccessToken: Optional[str] = None
    gclClientId: Optional[str] = None
    gclWebHook: Optional[str] = None
    gclClientSecret: Optional[str] = None
    bannerPicture: Optional[str] = None
    profilePicture: Optional[str] = None

class SchoolResponse(BaseModel):
    id: int
    userId: int
    businessName: str
    businessType: Optional[str] = None
    address: Optional[str] = None
    phoneNumber: Optional[str] = None
    belts: bool = True
    languageId: Optional[str] = "en"
    currencyId: Optional[str] = "USD"
    activities: Optional[str] = None
    facilities: Optional[str] = None
    description: Optional[str] = None
    bannerPicture: Optional[str] = None
    profilePicture: Optional[str] = None
    status: int = 1
