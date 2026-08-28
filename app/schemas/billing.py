from pydantic import BaseModel
from typing import Optional, Union

class AddCreditCardRequest(BaseModel):
    userId: Optional[Union[int, str]] = None
    cardNumber: str
    cardHolderName: Optional[str] = None
    cardBrand: Optional[str] = "Visa"
    expMonth: str
    expYear: str
    cvv: Optional[str] = None
    isDefault: Optional[bool] = False

class ChargePlanRequest(BaseModel):
    userId: Optional[Union[int, str]] = None
    planId: int
    amount: float
    currency: Optional[str] = "USD"
    paymentMethodId: Optional[str] = None
