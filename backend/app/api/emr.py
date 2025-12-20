"""
EMR (Electronic Medical Record) API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.schemas.patient import PatientResponse, PatientUpdate, PatientSearch
from app.models.patient import Patient

router = APIRouter()

@router.get("/patients", response_model=List[PatientResponse])
async def get_patients(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all patients"""
    patients = db.query(Patient).offset(skip).limit(limit).all()
    return patients

@router.get("/patient/{patient_id}", response_model=PatientResponse)
async def get_patient(patient_id: int, db: Session = Depends(get_db)):
    """Get patient by ID"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@router.get("/patient/emr/{emr_number}", response_model=PatientResponse)
async def get_patient_by_emr(emr_number: str, db: Session = Depends(get_db)):
    """Get patient by EMR number"""
    patient = db.query(Patient).filter(Patient.emr_number == emr_number).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@router.post("/search", response_model=List[PatientResponse])
async def search_patients(search: PatientSearch, db: Session = Depends(get_db)):
    """Search patients"""
    query = db.query(Patient)
    
    if search.citizen_id:
        query = query.filter(Patient.citizen_id.contains(search.citizen_id))
    if search.emr_number:
        query = query.filter(Patient.emr_number.contains(search.emr_number))
    if search.insurance_number:
        query = query.filter(Patient.insurance_number.contains(search.insurance_number))
    if search.phone_number:
        query = query.filter(Patient.phone_number.contains(search.phone_number))
    if search.full_name:
        query = query.filter(Patient.full_name.contains(search.full_name))
    
    patients = query.limit(50).all()
    return patients

@router.put("/patient/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: int,
    update: PatientUpdate,
    db: Session = Depends(get_db)
):
    """Update patient information"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Update fields
    for field, value in update.dict(exclude_unset=True).items():
        setattr(patient, field, value)
    
    db.commit()
    db.refresh(patient)
    return patient
