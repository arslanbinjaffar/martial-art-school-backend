from pydantic import BaseModel, ConfigDict
from typing import Optional, Any

class GetAppDataRequest(BaseModel):
    countryName: Optional[Any] = "United States"
    model_config = ConfigDict(extra="allow")

class GetScreenTranslationRequest(BaseModel):
    roleType: Optional[Any] = "SCHOOL"
    model_config = ConfigDict(extra="allow")
