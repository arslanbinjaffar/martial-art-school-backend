from pydantic import BaseModel
from typing import Optional, Union

class CreateFranchiseRequest(BaseModel):
    franchiseId: Optional[Union[int, str]] = None
    schoolId: Optional[Union[int, str]] = None
    ownerId: Optional[Union[int, str]] = None
    franchiseName: str
    franchiseType: Optional[str] = None
    address: Optional[str] = None
    phoneNumber: Optional[str] = None
    description: Optional[str] = None
    royaltyPercentage: Optional[str] = "10%"

class FranchiseResponse(BaseModel):
    id: int
    schoolId: int
    franchiseName: str
    franchiseType: Optional[str] = None
    address: Optional[str] = None
    phoneNumber: Optional[str] = None
    description: Optional[str] = None
    royaltyPercentage: Optional[str] = "10%"
    status: int = 1
