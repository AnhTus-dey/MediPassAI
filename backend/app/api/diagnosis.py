"""
AI Diagnosis API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.schemas.diagnosis import (
    DiagnosisCreate,
    DiagnosisResponse,
    RiskScoreResult,
    ChatbotRequest,
    ChatbotResponse
)
from app.models import Patient, Diagnosis
from app.ml.risk_score import risk_calculator
from app.services.vnpt_service import vnpt_service

router = APIRouter()


@router.post("/analyze", response_model=RiskScoreResult)
async def analyze_symptoms(
    data: DiagnosisCreate,
    db: Session = Depends(get_db)
):
    """
    Analyze symptoms and calculate risk score
    
    This is the core AI Pre-Diagnosis endpoint
    """
    try:
        # Get patient
        patient = db.query(Patient).filter(Patient.id == data.patient_id).first()
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        # Prepare data for risk calculation
        vital_signs = {
            "temperature": data.temperature,
            "blood_pressure_systolic": data.blood_pressure_systolic,
            "blood_pressure_diastolic": data.blood_pressure_diastolic,
            "heart_rate": data.heart_rate,
            "respiratory_rate": data.respiratory_rate,
            "oxygen_saturation": data.oxygen_saturation
        }
        
        medical_history = {
            "chronic_diseases": patient.chronic_diseases or "",
            "allergies": patient.allergies or ""
        }
        
        # Calculate risk score
        risk_score, risk_category, details = risk_calculator.calculate_risk_score(
            symptoms=data.symptoms,
            chief_complaint=data.chief_complaint,
            age=patient.age,
            vital_signs=vital_signs,
            medical_history=medical_history
        )
        
        # Suggest department
        dept_name, dept_code = risk_calculator.suggest_department(
            data.symptoms,
            data.chief_complaint
        )
        
        # Generate AI reasoning
        ai_reasoning = risk_calculator.generate_ai_reasoning(risk_score, details)
        
        # Priority level
        if risk_score >= 80:
            priority = "EMERGENCY"
        elif risk_score >= 60:
            priority = "HIGH"
        else:
            priority = "NORMAL"
        
        # Create diagnosis record
        diagnosis = Diagnosis(
            patient_id=data.patient_id,
            appointment_id=data.appointment_id,
            chief_complaint=data.chief_complaint,
            symptoms=data.symptoms,
            symptom_duration=data.symptom_duration,
            symptom_severity=data.symptom_severity,
            temperature=data.temperature,
            blood_pressure_systolic=data.blood_pressure_systolic,
            blood_pressure_diastolic=data.blood_pressure_diastolic,
            heart_rate=data.heart_rate,
            respiratory_rate=data.respiratory_rate,
            oxygen_saturation=data.oxygen_saturation,
            risk_score=risk_score,
            risk_category=risk_category,
            confidence_score=0.85,  # Mock confidence
            suggested_department=dept_name,
            suggested_department_code=dept_code,
            ai_reasoning=ai_reasoning,
            red_flags=details.get("red_flags", []),
            differential_diagnosis=[],
            processed_by_ai_version="1.0.0"
        )
        
        db.add(diagnosis)
        db.commit()
        db.refresh(diagnosis)
        
        # Prepare response
        return RiskScoreResult(
            risk_score=risk_score,
            risk_category=risk_category,
            confidence_score=0.85,
            priority_level=priority,
            suggested_department=dept_name,
            suggested_department_code=dept_code,
            suggested_icd_codes=[],
            ai_reasoning=ai_reasoning,
            differential_diagnosis=[],
            red_flags=details.get("red_flags", []),
            recommended_actions=[
                "Proceed to registration" if risk_score < 60 else "Priority check-in",
                "Prepare vital signs" if risk_score < 80 else "Immediate attention required"
            ],
            estimated_wait_time="15-30 minutes" if risk_score < 60 else "Immediate"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chatbot", response_model=ChatbotResponse)
async def chatbot_conversation(request: ChatbotRequest):
    """
    Chatbot for symptom collection
    """
    try:
        # Call VNPT Smartbot
        bot_result = await vnpt_service.chatbot_message(
            message=request.message,
            conversation_history=[
                {"message": msg.message, "sender": msg.sender}
                for msg in request.conversation_history
            ]
        )
        
        if not bot_result.get("success"):
            # Fallback response
            return ChatbotResponse(
                message="I understand. Can you tell me more about your symptoms?",
                follow_up_questions=["When did the symptoms start?", "How severe is the pain?"],
                should_collect_vitals=False,
                ready_for_diagnosis=False
            )
        
        # Determine if ready for diagnosis
        entities = bot_result.get("entities", [])
        symptom_count = len([e for e in entities if e.get("type") == "symptom"])
        ready = symptom_count >= 2  # At least 2 symptoms collected
        
        return ChatbotResponse(
            message=bot_result.get("response"),
            follow_up_questions=bot_result.get("follow_up_questions", []),
            suggested_symptoms=bot_result.get("suggested_symptoms", []),
            should_collect_vitals=ready,
            ready_for_diagnosis=ready
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/patient/{patient_id}", response_model=List[DiagnosisResponse])
async def get_patient_diagnoses(patient_id: int, db: Session = Depends(get_db)):
    """
    Get all diagnoses for a patient
    """
    diagnoses = db.query(Diagnosis).filter(
        Diagnosis.patient_id == patient_id
    ).order_by(Diagnosis.created_at.desc()).all()
    
    return diagnoses


@router.get("/{diagnosis_id}", response_model=DiagnosisResponse)
async def get_diagnosis(diagnosis_id: int, db: Session = Depends(get_db)):
    """
    Get specific diagnosis
    """
    diagnosis = db.query(Diagnosis).filter(Diagnosis.id == diagnosis_id).first()
    if not diagnosis:
        raise HTTPException(status_code=404, detail="Diagnosis not found")
    
    return diagnosis
