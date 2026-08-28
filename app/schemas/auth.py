from pydantic import BaseModel, EmailStr, field_validator, ConfigDict
from typing import Optional, Any

class UserSignUp(BaseModel):
    firstName: str
    lastName: str
    emailAddress: EmailStr
    phoneNumber: Optional[Any] = None
    password: str
    countryCode: Optional[Any] = "+1"
    countryName: Optional[Any] = "United States"
    channel: Optional[Any] = "Web"
    roleId: Optional[Any] = 1
    address: Optional[Any] = None
    city: Optional[Any] = None
    state: Optional[Any] = None
    model_config = ConfigDict(extra="allow")

    @field_validator("address", "city", "state", "phoneNumber", "countryCode", "countryName", "channel", mode="before")
    @classmethod
    def coerce_to_string_or_none(cls, v: Any) -> Optional[str]:
        if v is False or v is True or v is None:
            return None
        return str(v).strip()

    @field_validator("roleId", mode="before")
    @classmethod
    def coerce_role_id(cls, v: Any) -> int:
        if v is None or v is False or v is True:
            return 1
        try:
            return int(v)
        except (ValueError, TypeError):
            return 1

class UserSignIn(BaseModel):
    userName: Optional[Any] = None
    emailAddress: Optional[Any] = None
    password: str
    model_config = ConfigDict(extra="allow")

class OAuthSignIn(BaseModel):
    token: Optional[Any] = None
    accessToken: Optional[Any] = None
    authProvider: Optional[Any] = "google"
    email: Optional[Any] = None
    provider: Optional[Any] = "google"
    firstName: Optional[Any] = None
    lastName: Optional[Any] = None
    profilePictureURL: Optional[Any] = None
    model_config = ConfigDict(extra="allow")

class RefreshTokenRequest(BaseModel):
    refreshToken: Optional[Any] = None
    model_config = ConfigDict(extra="allow")

class GenerateOtpRequest(BaseModel):
    emailAddress: Optional[Any] = None
    phoneNumber: Optional[Any] = None
    destination: Optional[Any] = None
    useCase: Optional[Any] = "REGISTRATION"
    model_config = ConfigDict(extra="allow")

class VerifyOtpRequest(BaseModel):
    emailAddress: Optional[Any] = None
    phoneNumber: Optional[Any] = None
    destination: Optional[Any] = None
    otpCode: Optional[Any] = None
    otp: Optional[Any] = None
    useCase: Optional[Any] = "REGISTRATION"
    model_config = ConfigDict(extra="allow")

class ResetPasswordRequest(BaseModel):
    emailAddress: Optional[Any] = None
    destination: Optional[Any] = None
    newPassword: Optional[Any] = None
    password: Optional[Any] = None
    otpCode: Optional[Any] = None
    resetPasswordToken: Optional[Any] = None
    model_config = ConfigDict(extra="allow")
