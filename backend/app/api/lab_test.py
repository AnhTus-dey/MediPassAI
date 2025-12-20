"""
Lab Test API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.schemas.lab_test import (
    LabTestCreate, LabTestUpdate, LabTestResponse,
    LabTestResultUpdate, LabTestSummary, LabTestTypeResponse
)
from app.models.lab_test import LabTest, LabTestType

router = APIRouter()

def generate_test_number() -> str:
    return f"LAB{datetime.now().strftime('%Y%m%d%H%M%S')}"

@router.post("/", response_model=LabTestResponse, status_code=201)
async def create_lab_test(test: LabTestCreate, db: Session = Depends(get_db)):
    """Order new lab test"""
    test_type = db.query(LabTestType).filter(LabTestType.id == test.test_type_id).first()
    if not test_type:
        raise HTTPException(status_code=404, detail="Test type not found")
    
    db_test = LabTest(
        test_number=generate_test_number(),
        patient_id=test.patient_id,
        doctor_id=test.doctor_id,
        appointment_id=test.appointment_id,
        test_type_id=test.test_type_id,
        clinical_info=test.clinical_info,
        price=test_type.price
    )
    
    db.add(db_test)
    db.commit()
    db.refresh(db_test)
    
    return LabTestResponse(
        id=db_test.id,
        test_number=db_test.test_number,
        patient_id=db_test.patient_id,
        doctor_id=db_test.doctor_id,
        test_type_id=db_test.test_type_id,
        test_name=test_type.test_name,
        order_date=db_test.order_date,
        clinical_info=db_test.clinical_info,
        sample_collected=db_test.sample_collected,
        sample_collection_date=db_test.sample_collection_date,
        status=db_test.status,
        result_value=db_test.result_value,
        result_unit=db_test.result_unit,
        result_interpretation=db_test.result_interpretation,
        result_note=db_test.result_note,
        is_critical=db_test.is_critical,
        report_url=db_test.report_url,
        price=db_test.price,
        created_at=db_test.created_at
    )

@router.get("/patient/{patient_id}", response_model=List[LabTestSummary])
async def get_patient_lab_tests(patient_id: int, db: Session = Depends(get_db)):
    """Get patient's lab tests"""
    tests = db.query(LabTest).filter(LabTest.patient_id == patient_id).order_by(LabTest.order_date.desc()).all()
    
    result = []
    for t in tests:
        test_type = db.query(LabTestType).filter(LabTestType.id == t.test_type_id).first()
        result.append(LabTestSummary(
            id=t.id,
            test_number=t.test_number,
            test_name=test_type.test_name if test_type else "Unknown",
            order_date=t.order_date,
            status=t.status,
            result_interpretation=t.result_interpretation,
            is_critical=t.is_critical
        ))
    
    return result

@router.put("/{test_id}/result")
async def update_lab_test_result(test_id: int, result: LabTestResultUpdate, db: Session = Depends(get_db)):
    """Update lab test result"""
    test = db.query(LabTest).filter(LabTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    
    test.result_value = result.result_value
    test.result_unit = result.result_unit
    test.result_interpretation = result.result_interpretation
    test.result_note = result.result_note
    test.is_critical = result.is_critical
    test.tested_by = result.tested_by
    test.test_completed_at = datetime.utcnow()
    test.status = 'completed'
    
    db.commit()
    
    return {"message": "Test result updated successfully"}

@router.get("/types", response_model=List[LabTestTypeResponse])
async def get_lab_test_types(db: Session = Depends(get_db)):
    """Get all lab test types"""
    return db.query(LabTestType).filter(LabTestType.is_active == True).all()
