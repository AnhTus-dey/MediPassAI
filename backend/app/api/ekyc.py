"""
eKYC API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import Dict
import qrcode
import io
import base64
from datetime import datetime

from app.database import get_db
from app.schemas.patient import eKYCRequest, eKYCResponse, PatientResponse
from app.models.patient import Patient
from app.services.vnpt_service import vnpt_service

router = APIRouter()


def generate_emr_number() -> str:
    """Generate unique EMR number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"EMR{timestamp}"


def generate_qr_code(data: str) -> str:
    """Generate QR code and return as base64"""
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return base64.b64encode(buffer.getvalue()).decode()


@router.post("/verify", response_model=eKYCResponse)
async def verify_ekyc(
    request: eKYCRequest,
    db: Session = Depends(get_db)
):
    """
    Verify identity using eKYC (CCCD + Face)
    
    Process:
    1. Verify CCCD using VNPT eKYC
    2. Verify face match
    3. Check if patient exists
    4. Create or update EMR
    """
    try:
        # Call VNPT eKYC API
        ekyc_result = await vnpt_service.verify_ekyc(
            citizen_id_image=request.citizen_id_image,
            face_image=request.face_image
        )
        
        if not ekyc_result.get("success"):
            return eKYCResponse(
                success=False,
                message="eKYC verification failed",
                citizen_id=None
            )
        
        citizen_id = ekyc_result.get("citizen_id")
        
        # Check if patient exists
        patient = db.query(Patient).filter(Patient.citizen_id == citizen_id).first()
        
        if patient:
            # Update existing patient
            patient.ekyc_verified = True
            patient.ekyc_verified_at = datetime.utcnow()
            patient.face_encoding = ekyc_result.get("face_encoding", "")
            patient.updated_at = datetime.utcnow()
            
            db.commit()
            db.refresh(patient)
            
            return eKYCResponse(
                success=True,
                patient_id=patient.id,
                emr_number=patient.emr_number,
                message="Patient verified successfully",
                citizen_id=citizen_id,
                full_name=patient.full_name,
                date_of_birth=patient.date_of_birth,
                ekyc_confidence=ekyc_result.get("confidence")
            )
        
        else:
            # Create new patient
            emr_number = generate_emr_number()
            qr_data = f"EMR:{emr_number}:{citizen_id}"
            
            new_patient = Patient(
                citizen_id=citizen_id,
                full_name=ekyc_result.get("full_name"),
                date_of_birth=ekyc_result.get("date_of_birth"),
                gender=ekyc_result.get("gender", "Male"),
                address=ekyc_result.get("address"),
                emr_number=emr_number,
                qr_code_data=qr_data,
                face_encoding=ekyc_result.get("face_encoding", ""),
                ekyc_verified=True,
                ekyc_verified_at=datetime.utcnow()
            )
            
            db.add(new_patient)
            db.commit()
            db.refresh(new_patient)
            
            return eKYCResponse(
                success=True,
                patient_id=new_patient.id,
                emr_number=new_patient.emr_number,
                message="New patient registered successfully",
                citizen_id=citizen_id,
                full_name=new_patient.full_name,
                date_of_birth=new_patient.date_of_birth,
                ekyc_confidence=ekyc_result.get("confidence")
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ocr/insurance")
async def ocr_insurance_card(
    insurance_image: str,
    patient_id: int,
    db: Session = Depends(get_db)
):
    """
    Extract insurance card information using OCR
    """
    try:
        # Call VNPT OCR API
        ocr_result = await vnpt_service.ocr_insurance_card(insurance_image)
        
        if not ocr_result.get("success"):
            raise HTTPException(status_code=400, detail="OCR failed")
        
        # Update patient insurance info
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        patient.insurance_number = ocr_result.get("insurance_number")
        patient.insurance_type = ocr_result.get("insurance_type")
        patient.insurance_valid_from = ocr_result.get("valid_from")
        patient.insurance_valid_to = ocr_result.get("valid_to")
        patient.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(patient)
        
        return {
            "success": True,
            "message": "Insurance information updated",
            "data": ocr_result
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/qr/{emr_number}")
async def get_qr_code(emr_number: str, db: Session = Depends(get_db)):
    """
    Generate QR code for EMR
    """
    patient = db.query(Patient).filter(Patient.emr_number == emr_number).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    qr_data = patient.qr_code_data or f"EMR:{emr_number}:{patient.citizen_id}"
    qr_image = generate_qr_code(qr_data)
    
    return {
        "success": True,
        "emr_number": emr_number,
        "qr_code": qr_image,
        "qr_data": qr_data
    }
