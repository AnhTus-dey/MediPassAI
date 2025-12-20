"""
Payment Model - Quản lý thanh toán
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum
from app.database import Base


class PaymentMethod(str, Enum):
    """Payment method enum"""
    CASH = "cash"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    BANK_TRANSFER = "bank_transfer"
    MOMO = "momo"
    VNPAY = "vnpay"
    ZALOPAY = "zalopay"
    INSURANCE = "insurance"


class PaymentStatus(str, Enum):
    """Payment status enum"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"


class Invoice(Base):
    """Medical Invoice - Hóa đơn viện phí"""
    __tablename__ = "invoices"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Invoice Number
    invoice_number = Column(String(50), unique=True, index=True, nullable=False)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), index=True)
    
    # Invoice Details
    invoice_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    due_date = Column(DateTime)
    
    # Amounts
    subtotal = Column(Float, default=0.0, nullable=False)  # Tổng trước giảm
    discount_amount = Column(Float, default=0.0)  # Giảm giá
    tax_amount = Column(Float, default=0.0)  # VAT
    total_amount = Column(Float, default=0.0, nullable=False)  # Tổng cộng
    
    # Insurance
    insurance_coverage = Column(Float, default=0.0)  # BHYT chi trả
    insurance_claim_number = Column(String(50))
    
    # Patient Payment
    patient_payment = Column(Float, default=0.0)  # Bệnh nhân trả
    
    # Status
    status = Column(String(20), default='pending', index=True)  # pending, paid, partial, cancelled
    is_paid = Column(Boolean, default=False)
    paid_at = Column(DateTime)
    
    # Line Items
    items = Column(JSON)  # List of invoice items
    
    # Notes
    notes = Column(Text)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(255))
    
    # Relationships
    patient = relationship("Patient", foreign_keys=[patient_id])
    payments = relationship("Payment", back_populates="invoice", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Invoice(number={self.invoice_number}, total={self.total_amount})>"
    
    @property
    def balance_due(self):
        """Calculate remaining balance"""
        paid = sum(p.amount for p in self.payments if p.status == PaymentStatus.COMPLETED)
        return self.patient_payment - paid


class Payment(Base):
    """Payment Transaction"""
    __tablename__ = "payments"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Payment Number
    payment_number = Column(String(50), unique=True, index=True, nullable=False)
    transaction_id = Column(String(100), unique=True, index=True)  # External transaction ID
    
    # Foreign Keys
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    
    # Payment Details
    payment_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default='VND')
    
    # Method
    payment_method = Column(SQLEnum(PaymentMethod), nullable=False)
    payment_gateway = Column(String(50))  # VNPAY, MoMo, ZaloPay...
    
    # Status
    status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, index=True)
    
    # Card Details (if card payment)
    card_type = Column(String(20))  # Visa, Mastercard...
    card_last4 = Column(String(4))  # Last 4 digits
    
    # Bank Transfer Details
    bank_name = Column(String(100))
    account_number = Column(String(50))
    transfer_reference = Column(String(100))
    
    # Receipt
    receipt_number = Column(String(50))
    receipt_url = Column(String(500))
    
    # Gateway Response
    gateway_response = Column(JSON)  # Full gateway response
    gateway_message = Column(String(255))
    
    # Refund Info
    refunded_amount = Column(Float, default=0.0)
    refund_reason = Column(Text)
    refunded_at = Column(DateTime)
    
    # Notes
    notes = Column(Text)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    processed_by = Column(String(255))
    
    # Relationships
    invoice = relationship("Invoice", back_populates="payments")
    patient = relationship("Patient", foreign_keys=[patient_id])
    
    def __repr__(self):
        return f"<Payment(number={self.payment_number}, amount={self.amount}, status={self.status})>"
    
    @property
    def is_successful(self):
        """Check if payment is successful"""
        return self.status == PaymentStatus.COMPLETED
