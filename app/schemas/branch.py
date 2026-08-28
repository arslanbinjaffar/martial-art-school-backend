from pydantic import BaseModel
from typing import Optional, Union

class CreateBranchRequest(BaseModel):
    branchId: Optional[Union[int, str]] = None
    schoolId: Optional[Union[int, str]] = None
    userId: Optional[Union[int, str]] = None
    branchName: str
    branchType: Optional[str] = None
    address: Optional[str] = None
    phoneNumber: Optional[str] = None
    belts: Optional[bool] = True
    activities: Optional[str] = None
    facilities: Optional[str] = None
    description: Optional[str] = None
    stripePublicKey: Optional[str] = None
    stripeSecretKey: Optional[str] = None
    gclAccessToken: Optional[str] = None
    gclClientId: Optional[str] = None
    gclWebHook: Optional[str] = None
    gclClientSecret: Optional[str] = None
    schoolStripeMethod: Optional[str] = None
    schoolGclMethod: Optional[str] = None

class BranchResponse(BaseModel):
    id: int
    schoolId: int
    branchName: str
    branchType: Optional[str] = None
    address: Optional[str] = None
    phoneNumber: Optional[str] = None
    belts: bool = True
    activities: Optional[str] = None
    facilities: Optional[str] = None
    description: Optional[str] = None
    status: int = 1
