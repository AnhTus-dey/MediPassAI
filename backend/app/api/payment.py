"""
Payment API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.schemas.payment import (
    InvoiceCreate, InvoiceResponse, PaymentCreate, 
    PaymentResponse, PaymentSummary
)
from app.models.payment import Invoice, Payment, PaymentStatus

router = APIRouter()

def generate_invoice_number() -> str:
    return f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}"

def generate_payment_number() -> str:
    return f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}"

@router.post("/invoices", response_model=InvoiceResponse, status_code=201)
async def create_invoice(invoice: InvoiceCreate, db: Session = Depends(get_db)):
    """Create new invoice"""
    # Calculate totals
    subtotal = sum(item.total for item in invoice.items)
    tax_amount = subtotal * 0.1  # 10% VAT
    total_amount = subtotal + tax_amount - invoice.discount_amount
    patient_payment = total_amount - invoice.insurance_coverage
    
    db_invoice = Invoice(
        invoice_number=generate_invoice_number(),
        patient_id=invoice.patient_id,
        appointment_id=invoice.appointment_id,
        subtotal=subtotal,
        discount_amount=invoice.discount_amount,
        tax_amount=tax_amount,
        total_amount=total_amount,
        insurance_coverage=invoice.insurance_coverage,
        patient_payment=patient_payment,
        items=[item.dict() for item in invoice.items],
        notes=invoice.notes
    )
    
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    
    return InvoiceResponse(
        id=db_invoice.id,
        invoice_number=db_invoice.invoice_number,
        patient_id=db_invoice.patient_id,
        appointment_id=db_invoice.appointment_id,
        invoice_date=db_invoice.invoice_date,
        subtotal=db_invoice.subtotal,
        discount_amount=db_invoice.discount_amount,
        tax_amount=db_invoice.tax_amount,
        total_amount=db_invoice.total_amount,
        insurance_coverage=db_invoice.insurance_coverage,
        patient_payment=db_invoice.patient_payment,
        status=db_invoice.status,
        is_paid=db_invoice.is_paid,
        balance_due=db_invoice.balance_due,
        items=db_invoice.items,
        created_at=db_invoice.created_at
    )

@router.get("/invoices/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    """Get invoice by ID"""
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    return InvoiceResponse(
        id=invoice.id,
        invoice_number=invoice.invoice_number,
        patient_id=invoice.patient_id,
        appointment_id=invoice.appointment_id,
        invoice_date=invoice.invoice_date,
        subtotal=invoice.subtotal,
        discount_amount=invoice.discount_amount,
        tax_amount=invoice.tax_amount,
        total_amount=invoice.total_amount,
        insurance_coverage=invoice.insurance_coverage,
        patient_payment=invoice.patient_payment,
        status=invoice.status,
        is_paid=invoice.is_paid,
        balance_due=invoice.balance_due,
        items=invoice.items,
        created_at=invoice.created_at
    )

@router.get("/invoices/patient/{patient_id}")
async def get_patient_invoices(patient_id: int, db: Session = Depends(get_db)):
    """Get patient's invoices"""
    invoices = db.query(Invoice).filter(Invoice.patient_id == patient_id).order_by(Invoice.invoice_date.desc()).all()
    return [
        {
            "id": inv.id,
            "invoice_number": inv.invoice_number,
            "invoice_date": inv.invoice_date,
            "total_amount": inv.total_amount,
            "patient_payment": inv.patient_payment,
            "status": inv.status,
            "is_paid": inv.is_paid,
            "balance_due": inv.balance_due
        }
        for inv in invoices
    ]

@router.post("/payments", response_model=PaymentResponse, status_code=201)
async def create_payment(payment: PaymentCreate, db: Session = Depends(get_db)):
    """Process payment"""
    # Verify invoice exists
    invoice = db.query(Invoice).filter(Invoice.id == payment.invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    # Check if already paid
    if invoice.is_paid:
        raise HTTPException(status_code=400, detail="Invoice already paid")
    
    db_payment = Payment(
        payment_number=generate_payment_number(),
        transaction_id=f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}",
        invoice_id=payment.invoice_id,
        patient_id=payment.patient_id,
        amount=payment.amount,
        payment_method=payment.payment_method,
        payment_gateway=payment.payment_gateway,
        card_type=payment.card_type,
        card_last4=payment.card_last4,
        bank_name=payment.bank_name,
        transfer_reference=payment.transfer_reference,
        status=PaymentStatus.COMPLETED,  # Mock: auto complete
        receipt_number=f"RCP{datetime.now().strftime('%Y%m%d%H%M%S')}"
    )
    
    db.add(db_payment)
    
    # Update invoice
    invoice.is_paid = True
    invoice.paid_at = datetime.utcnow()
    invoice.status = 'paid'
    
    db.commit()
    db.refresh(db_payment)
    
    return PaymentResponse(
        id=db_payment.id,
        payment_number=db_payment.payment_number,
        transaction_id=db_payment.transaction_id,
        invoice_id=db_payment.invoice_id,
        patient_id=db_payment.patient_id,
        payment_date=db_payment.payment_date,
        amount=db_payment.amount,
        currency=db_payment.currency,
        payment_method=db_payment.payment_method,
        payment_gateway=db_payment.payment_gateway,
        status=db_payment.status.value,
        receipt_number=db_payment.receipt_number,
        receipt_url=db_payment.receipt_url,
        is_successful=db_payment.is_successful,
        created_at=db_payment.created_at
    )

@router.get("/payments/{payment_id}", response_model=PaymentResponse)
async def get_payment(payment_id: int, db: Session = Depends(get_db)):
    """Get payment by ID"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    return PaymentResponse(
        id=payment.id,
        payment_number=payment.payment_number,
        transaction_id=payment.transaction_id,
        invoice_id=payment.invoice_id,
        patient_id=payment.patient_id,
        payment_date=payment.payment_date,
        amount=payment.amount,
        currency=payment.currency,
        payment_method=payment.payment_method,
        payment_gateway=payment.payment_gateway,
        status=payment.status.value,
        receipt_number=payment.receipt_number,
        receipt_url=payment.receipt_url,
        is_successful=payment.is_successful,
        created_at=payment.created_at
    )

@router.get("/payments/patient/{patient_id}")
async def get_patient_payments(patient_id: int, db: Session = Depends(get_db)):
    """Get patient's payment history"""
    payments = db.query(Payment).filter(Payment.patient_id == patient_id).order_by(Payment.payment_date.desc()).all()
    return [
        {
            "id": p.id,
            "payment_number": p.payment_number,
            "payment_date": p.payment_date,
            "amount": p.amount,
            "payment_method": p.payment_method,
            "status": p.status.value,
            "receipt_number": p.receipt_number
        }
        for p in payments
    ]

@router.get("/summary/patient/{patient_id}", response_model=PaymentSummary)
async def get_payment_summary(patient_id: int, db: Session = Depends(get_db)):
    """Get payment summary for patient"""
    invoices = db.query(Invoice).filter(Invoice.patient_id == patient_id).all()
    
    total_invoices = len(invoices)
    total_paid = sum(inv.total_amount for inv in invoices if inv.is_paid)
    total_pending = sum(inv.balance_due for inv in invoices if not inv.is_paid)
    total_overdue = sum(1 for inv in invoices if not inv.is_paid and inv.due_date and inv.due_date < datetime.utcnow())
    
    return PaymentSummary(
        total_invoices=total_invoices,
        total_paid=total_paid,
        total_pending=total_pending,
        total_overdue=total_overdue
    )
