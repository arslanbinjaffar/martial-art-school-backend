from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base

class CreditCard(Base):
    __tablename__ = "credit_cards"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    cardHolderName = Column(String(100), nullable=True)
    cardNumberLast4 = Column(String(4), nullable=False)
    cardBrand = Column(String(50), default="Visa")  # Visa, MasterCard, etc.
    expMonth = Column(String(2), nullable=False)
    expYear = Column(String(4), nullable=False)
    isDefault = Column(Boolean, default=False)
    stripePaymentMethodId = Column(String(100), nullable=True)
    isDeleted = Column(Boolean, default=False)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    userId = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    planName = Column(String(100), nullable=True)
    status = Column(String(50), default="Completed")  # Completed, Pending, Failed
    paymentMethod = Column(String(50), default="Credit Card")
    transactionReference = Column(String(100), nullable=True)
    createdDateTime = Column(DateTime(timezone=True), server_default=func.now())
