from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import uuid
import time

from app.core.database import get_db
from app.core.response import success_response, error_response
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.billing import CreditCard, Transaction
from app.schemas.billing import AddCreditCardRequest, ChargePlanRequest

router = APIRouter()

SAMPLE_PLANS = [
    {
        "planId": 1,
        "planName": "Standard Dojo Plan",
        "description": "Full school management, student roster, belt progression, and single branch",
        "validityDays": 30,
        "isActive": True,
        "getProfessionalPlansPriceResponse": [
            {
                "id": 1,
                "countryName": "United States",
                "countryFlagURL": "https://flagcdn.com/w40/us.png",
                "currency": "USD",
                "currencySymbol": "$",
                "currencySymbolBase64": "JA==",
                "subscriptionAmount": "49.00",
                "subTotal": "49.00",
                "discountAmount": "0.00",
                "gst": "0.00",
                "totalServiceFee": "0.00",
                "grandTotal": "49.00",
                "serviceFee": {
                    "stripeFeePercentAmount": "2.9",
                    "stripeFixedFeeAmount": "0.30",
                    "vatAmount": "0.00"
                }
            }
        ],
        "getProfessionalPlansSlapsResponse": [
            {"slabId": 1, "slabName": "Up to 50 Active Students", "description": "Single location Dojo", "isActive": True}
        ]
    },
    {
        "planId": 2,
        "planName": "Multi-Branch & Franchise Pro",
        "description": "Unlimited branches, full tournament management, online payments, multi-location analytics",
        "validityDays": 365,
        "isActive": True,
        "getProfessionalPlansPriceResponse": [
            {
                "id": 2,
                "countryName": "United States",
                "countryFlagURL": "https://flagcdn.com/w40/us.png",
                "currency": "USD",
                "currencySymbol": "$",
                "currencySymbolBase64": "JA==",
                "subscriptionAmount": "499.00",
                "subTotal": "499.00",
                "discountAmount": "50.00",
                "gst": "0.00",
                "totalServiceFee": "0.00",
                "grandTotal": "449.00",
                "serviceFee": {
                    "stripeFeePercentAmount": "2.9",
                    "stripeFixedFeeAmount": "0.30",
                    "vatAmount": "0.00"
                }
            }
        ],
        "getProfessionalPlansSlapsResponse": [
            {"slabId": 2, "slabName": "Unlimited Branches & Franchises", "description": "Full enterprise features", "isActive": True}
        ]
    }
]

def format_card(card: CreditCard) -> dict:
    return {
        "id": card.id,
        "cardId": card.id,
        "userId": card.userId,
        "cardHolderName": card.cardHolderName or "",
        "cardNumberLast4": card.cardNumberLast4,
        "cardBrand": card.cardBrand,
        "expMonth": card.expMonth,
        "expYear": card.expYear,
        "isDefault": card.isDefault,
        "createdDateTime": card.createdDateTime.isoformat() if card.createdDateTime else ""
    }

@router.post("/creditCard/addCreditCard")
@router.post("/addCreditCard")
async def add_credit_card(
    payload: AddCreditCardRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    
    last4 = payload.cardNumber[-4:] if len(payload.cardNumber) >= 4 else "4242"
    
    # If default, clear other defaults
    if payload.isDefault:
        existing_cards = await db.execute(select(CreditCard).where(CreditCard.userId == user_id))
        for c in existing_cards.scalars().all():
            c.isDefault = False
            
    card = CreditCard(
        userId=user_id,
        cardHolderName=payload.cardHolderName or "Card Holder",
        cardNumberLast4=last4,
        cardBrand=payload.cardBrand or "Visa",
        expMonth=payload.expMonth,
        expYear=payload.expYear,
        isDefault=bool(payload.isDefault),
        stripePaymentMethodId=f"pm_{uuid.uuid4().hex[:14]}"
    )
    db.add(card)
    await db.commit()
    await db.refresh(card)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_card(card), message="Credit card added successfully", exec_time=exec_time)

@router.get("/creditCard/loadAllCreditCards")
@router.get("/loadAllCreditCards")
async def load_all_credit_cards(
    userId: Optional[int] = Query(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = userId or (current_user.id if current_user else 1)
    
    stmt = select(CreditCard).where(CreditCard.userId == int(user_id), CreditCard.isDeleted == False)
    res = await db.execute(stmt)
    cards = res.scalars().all()
    
    results = [format_card(c) for c in cards]
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=results, message="Cards loaded", exec_time=exec_time)

@router.post("/creditCard/markCreditCardDefault")
@router.put("/creditCard/markCreditCardDefault")
async def mark_credit_card_default(cardId: int = Query(...), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    stmt = select(CreditCard).where(CreditCard.id == cardId, CreditCard.isDeleted == False)
    res = await db.execute(stmt)
    card = res.scalar_one_or_none()
    if not card:
        return error_response("Card not found", code=404)
        
    # Unset other defaults
    all_cards = await db.execute(select(CreditCard).where(CreditCard.userId == card.userId))
    for c in all_cards.scalars().all():
        c.isDefault = False
        
    card.isDefault = True
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=format_card(card), message="Card marked default", exec_time=exec_time)

@router.delete("/creditCard/deleteCreditCard")
@router.post("/creditCard/deleteCreditCard")
async def delete_credit_card(cardId: Optional[int] = Query(None), payload: dict = None, db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    c_id = cardId or (payload.get("cardId") if payload else None)
    if not c_id:
        return error_response("cardId is required", code=400)
        
    stmt = select(CreditCard).where(CreditCard.id == int(c_id), CreditCard.isDeleted == False)
    res = await db.execute(stmt)
    card = res.scalar_one_or_none()
    if not card:
        return error_response("Card not found", code=404)
        
    card.isDeleted = True
    await db.commit()
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results={"deleted": True}, message="Card deleted", exec_time=exec_time)

@router.get("/professional/plans/getPlansDetails")
@router.post("/professional/plans/getPlansDetails")
async def get_plans_details():
    return success_response(results=SAMPLE_PLANS, message="Plans loaded successfully")

@router.post("/creditCard/chargeCustomerByPlan")
@router.post("/chargeCustomerByPlan")
async def charge_plan(
    payload: ChargePlanRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = int(payload.userId) if payload.userId else (current_user.id if current_user else 1)
    
    plan_names = {
        1: "Starter Dojo Pass ($49/mo)",
        2: "Unlimited Warrior Monthly Pass ($89/mo)",
        3: "Black Belt VIP Elite ($149/mo)"
    }
    resolved_plan_name = plan_names.get(int(payload.planId), f"Plan #{payload.planId}")
    
    txn = Transaction(
        userId=user_id,
        amount=payload.amount,
        currency=payload.currency or "USD",
        planName=resolved_plan_name,
        status="Completed",
        paymentMethod="Credit Card (Stripe)",
        transactionReference=f"txn_{uuid.uuid4().hex[:10]}"
    )
    db.add(txn)
    await db.commit()
    await db.refresh(txn)
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(
        results={
            "transactionId": txn.id,
            "reference": txn.transactionReference,
            "status": "Success",
            "amount": txn.amount,
            "currency": txn.currency
        },
        message="Payment processed successfully",
        exec_time=exec_time
    )

@router.get("/getTransactionHistory")
@router.post("/getTransactionHistory")
async def get_transaction_history(
    userId: Optional[int] = Query(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    start_time = time.time()
    user_id = userId or (current_user.id if current_user else 1)
    
    stmt = select(Transaction).where(Transaction.userId == int(user_id)).order_by(Transaction.id.desc())
    res = await db.execute(stmt)
    txns = res.scalars().all()
    
    results = [
        {
            "id": t.id,
            "amount": t.amount,
            "currency": t.currency,
            "planName": t.planName,
            "status": t.status,
            "paymentMethod": t.paymentMethod,
            "transactionReference": t.transactionReference,
            "createdDateTime": t.createdDateTime.isoformat() if t.createdDateTime else ""
        }
        for t in txns
    ]
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=results, message="Transaction history loaded", exec_time=exec_time)
