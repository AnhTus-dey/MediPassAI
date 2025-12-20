"""
Medical Imaging API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models.medical_imaging import MedicalImaging, ImagingType

router = APIRouter()

def generate_imaging_number() -> str:
    return f"IMG{datetime.now().strftime('%Y%m%d%H%M%S')}"

@router.post("/", status_code=201)
async def create_imaging_order(
    patient_id: int,
    doctor_id: int,
    imaging_type_id: int,
    clinical_indication: str,
    appointment_id: int = None,
    db: Session = Depends(get_db)
):
    """Order new imaging"""
    imaging_type = db.query(ImagingType).filter(ImagingType.id == imaging_type_id).first()
    if not imaging_type:
        raise HTTPException(status_code=404, detail="Imaging type not found")
    
    imaging = MedicalImaging(
        imaging_number=generate_imaging_number(),
        patient_id=patient_id,
        doctor_id=doctor_id,
        appointment_id=appointment_id,
        imaging_type_id=imaging_type_id,
        clinical_indication=clinical_indication,
        price=imaging_type.price
    )
    
    db.add(imaging)
    db.commit()
    db.refresh(imaging)
    
    return {
        "id": imaging.id,
        "imaging_number": imaging.imaging_number,
        "imaging_type": imaging_type.imaging_name,
        "status": imaging.status
    }

@router.get("/patient/{patient_id}")
async def get_patient_imagings(patient_id: int, db: Session = Depends(get_db)):
    """Get patient's imaging records"""
    imagings = db.query(MedicalImaging).filter(
        MedicalImaging.patient_id == patient_id
    ).order_by(MedicalImaging.order_date.desc()).all()
    
    result = []
    for img in imagings:
        img_type = db.query(ImagingType).filter(ImagingType.id == img.imaging_type_id).first()
        result.append({
            "id": img.id,
            "imaging_number": img.imaging_number,
            "imaging_type": img_type.imaging_name if img_type else "Unknown",
            "order_date": img.order_date,
            "status": img.status,
            "is_urgent": img.is_urgent
        })
    
    return result

@router.put("/{imaging_id}/report")
async def add_imaging_report(
    imaging_id: int,
    findings: str,
    impression: str,
    radiologist_name: str,
    db: Session = Depends(get_db)
):
    """Add radiologist report"""
    imaging = db.query(MedicalImaging).filter(MedicalImaging.id == imaging_id).first()
    if not imaging:
        raise HTTPException(status_code=404, detail="Imaging not found")
    
    imaging.findings = findings
    imaging.impression = impression
    imaging.radiologist_name = radiologist_name
    imaging.report_date = datetime.utcnow()
    imaging.status = 'reported'
    
    db.commit()
    
    return {"message": "Report added successfully"}

@router.get("/types")
async def get_imaging_types(db: Session = Depends(get_db)):
    """Get all imaging types"""
    return db.query(ImagingType).filter(ImagingType.is_active == True).all()
