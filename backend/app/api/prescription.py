"""
Prescription API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta

from app.database import get_db
from app.schemas.prescription import (
    PrescriptionCreate, PrescriptionUpdate, PrescriptionResponse,
    PrescriptionSummary, MedicineResponse
)
from app.models.prescription import Prescription, PrescriptionItem, Medicine
from app.models.patient import Patient
from app.models.doctor import Doctor

router = APIRouter()


def generate_prescription_number() -> str:
    """Generate unique prescription number"""
    return f"RX{datetime.now().strftime('%Y%m%d%H%M%S')}"


@router.post("/", response_model=PrescriptionResponse, status_code=201)
async def create_prescription(
    prescription: PrescriptionCreate,
    db: Session = Depends(get_db)
):
    """Create new prescription"""
    # Verify patient and doctor exist
    patient = db.query(Patient).filter(Patient.id == prescription.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    doctor = db.query(Doctor).filter(Doctor.id == prescription.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Create prescription
    db_prescription = Prescription(
        prescription_number=generate_prescription_number(),
        patient_id=prescription.patient_id,
        doctor_id=prescription.doctor_id,
        appointment_id=prescription.appointment_id,
        diagnosis_id=prescription.diagnosis_id,
        diagnosis_text=prescription.diagnosis_text,
        icd_code=prescription.icd_code,
        general_instructions=prescription.general_instructions,
        follow_up_date=prescription.follow_up_date,
        valid_until=datetime.utcnow() + timedelta(days=30)
    )
    
    # Calculate total amount
    total_amount = 0.0
    
    # Add prescription items
    for item in prescription.items:
        medicine = db.query(Medicine).filter(Medicine.id == item.medicine_id).first()
        if not medicine:
            raise HTTPException(status_code=404, detail=f"Medicine {item.medicine_id} not found")
        
        item_total = (medicine.unit_price or 0) * item.quantity
        total_amount += item_total
        
        db_item = PrescriptionItem(
            medicine_id=item.medicine_id,
            quantity=item.quantity,
            dosage=item.dosage,
            frequency=item.frequency,
            duration=item.duration,
            timing=item.timing,
            special_instructions=item.special_instructions,
            unit_price=medicine.unit_price,
            total_price=item_total
        )
        db_prescription.items.append(db_item)
    
    # Set amounts
    db_prescription.total_amount = total_amount
    # Mock: 70% BHYT coverage
    db_prescription.insurance_coverage = total_amount * 0.7
    db_prescription.patient_payment = total_amount - db_prescription.insurance_coverage
    
    db.add(db_prescription)
    db.commit()
    db.refresh(db_prescription)
    
    # Build response with items
    response = PrescriptionResponse(
        id=db_prescription.id,
        prescription_number=db_prescription.prescription_number,
        patient_id=db_prescription.patient_id,
        doctor_id=db_prescription.doctor_id,
        appointment_id=db_prescription.appointment_id,
        diagnosis_text=db_prescription.diagnosis_text,
        icd_code=db_prescription.icd_code,
        prescription_date=db_prescription.prescription_date,
        valid_until=db_prescription.valid_until,
        general_instructions=db_prescription.general_instructions,
        follow_up_date=db_prescription.follow_up_date,
        status=db_prescription.status,
        total_amount=db_prescription.total_amount,
        insurance_coverage=db_prescription.insurance_coverage,
        patient_payment=db_prescription.patient_payment,
        created_at=db_prescription.created_at,
        items=[
            {
                "id": item.id,
                "medicine_id": item.medicine_id,
                "medicine_name": db.query(Medicine).filter(Medicine.id == item.medicine_id).first().medicine_name,
                "quantity": item.quantity,
                "dosage": item.dosage,
                "frequency": item.frequency,
                "duration": item.duration,
                "timing": item.timing,
                "special_instructions": item.special_instructions,
                "unit_price": item.unit_price,
                "total_price": item.total_price
            }
            for item in db_prescription.items
        ]
    )
    
    return response


@router.get("/{prescription_id}", response_model=PrescriptionResponse)
async def get_prescription(prescription_id: int, db: Session = Depends(get_db)):
    """Get prescription by ID"""
    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")
    
    # Build response
    response = PrescriptionResponse(
        id=prescription.id,
        prescription_number=prescription.prescription_number,
        patient_id=prescription.patient_id,
        doctor_id=prescription.doctor_id,
        appointment_id=prescription.appointment_id,
        diagnosis_text=prescription.diagnosis_text,
        icd_code=prescription.icd_code,
        prescription_date=prescription.prescription_date,
        valid_until=prescription.valid_until,
        general_instructions=prescription.general_instructions,
        follow_up_date=prescription.follow_up_date,
        status=prescription.status,
        total_amount=prescription.total_amount,
        insurance_coverage=prescription.insurance_coverage,
        patient_payment=prescription.patient_payment,
        created_at=prescription.created_at,
        items=[
            {
                "id": item.id,
                "medicine_id": item.medicine_id,
                "medicine_name": db.query(Medicine).filter(Medicine.id == item.medicine_id).first().medicine_name,
                "quantity": item.quantity,
                "dosage": item.dosage,
                "frequency": item.frequency,
                "duration": item.duration,
                "timing": item.timing,
                "special_instructions": item.special_instructions,
                "unit_price": item.unit_price,
                "total_price": item.total_price
            }
            for item in prescription.items
        ]
    )
    
    return response


@router.get("/patient/{patient_id}", response_model=List[PrescriptionSummary])
async def get_patient_prescriptions(patient_id: int, db: Session = Depends(get_db)):
    """Get all prescriptions for a patient"""
    prescriptions = db.query(Prescription).filter(
        Prescription.patient_id == patient_id
    ).order_by(Prescription.prescription_date.desc()).all()
    
    result = []
    for p in prescriptions:
        doctor = db.query(Doctor).filter(Doctor.id == p.doctor_id).first()
        result.append(PrescriptionSummary(
            id=p.id,
            prescription_number=p.prescription_number,
            prescription_date=p.prescription_date,
            doctor_name=doctor.full_name if doctor else "Unknown",
            total_amount=p.total_amount,
            status=p.status,
            total_items=len(p.items)
        ))
    
    return result


@router.put("/{prescription_id}/dispense")
async def dispense_prescription(
    prescription_id: int,
    update: PrescriptionUpdate,
    db: Session = Depends(get_db)
):
    """Mark prescription as dispensed"""
    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not prescription:
        raise HTTPException(status_code=404, detail="Prescription not found")
    
    prescription.status = 'dispensed'
    prescription.dispensed_at = datetime.utcnow()
    prescription.dispensed_by = update.dispensed_by
    
    # Mark all items as dispensed
    for item in prescription.items:
        item.is_dispensed = True
    
    db.commit()
    
    return {"message": "Prescription dispensed successfully"}


@router.get("/medicines/", response_model=List[MedicineResponse])
async def get_medicines(
    skip: int = 0,
    limit: int = 50,
    search: str = None,
    db: Session = Depends(get_db)
):
    """Get list of medicines"""
    query = db.query(Medicine).filter(Medicine.is_active == True)
    
    if search:
        query = query.filter(Medicine.medicine_name.contains(search))
    
    medicines = query.offset(skip).limit(limit).all()
    return medicines
