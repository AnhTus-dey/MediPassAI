"""
Payment Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class InvoiceItemCreate(BaseModel):
    """Invoice line item"""
    description: str
    quantity: int = Field(..., ge=1)
    unit_price: float = Field(..., ge=0)
    total: float = Field(..., ge=0)


class InvoiceCreate(BaseModel):
    """Create invoice"""
    patient_id: int
    appointment_id: Optional[int] = None
    items: List[InvoiceItemCreate] = Field(..., min_items=1)
    discount_amount: float = Field(default=0.0, ge=0)
    insurance_coverage: float = Field(default=0.0, ge=0)
    notes: Optional[str] = None


class InvoiceResponse(BaseModel):
    """Invoice response"""
    id: int
    invoice_number: str
    patient_id: int
    appointment_id: Optional[int] = None
    invoice_date: datetime
    subtotal: float
    discount_amount: float
    tax_amount: float
    total_amount: float
    insurance_coverage: float
    patient_payment: float
    status: str
    is_paid: bool
    balance_due: float
    items: List[Dict]
    created_at: datetime
    
    class Config:
        from_attributes = True


class PaymentCreate(BaseModel):
    """Create payment"""
    invoice_id: int
    patient_id: int
    amount: float = Field(..., gt=0)
    payment_method: str = Field(..., pattern="^(cash|credit_card|debit_card|bank_transfer|momo|vnpay|zalopay)$")
    payment_gateway: Optional[str] = None
    card_type: Optional[str] = None
    card_last4: Optional[str] = None
    bank_name: Optional[str] = None
    transfer_reference: Optional[str] = None


class PaymentResponse(BaseModel):
    """Payment response"""
    id: int
    payment_number: str
    transaction_id: Optional[str] = None
    invoice_id: int
    patient_id: int
    payment_date: datetime
    amount: float
    currency: str
    payment_method: str
    payment_gateway: Optional[str] = None
    status: str
    receipt_number: Optional[str] = None
    receipt_url: Optional[str] = None
    is_successful: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class PaymentSummary(BaseModel):
    """Payment summary"""
    total_invoices: int
    total_paid: float
    total_pending: float
    total_overdue: int
