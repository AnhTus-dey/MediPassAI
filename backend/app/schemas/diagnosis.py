"""
Diagnosis Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class SymptomInput(BaseModel):
    """Schema for symptom input"""
    chief_complaint: str = Field(..., min_length=1)
    symptoms: List[str] = Field(..., min_items=1)
    symptom_duration: str  # e.g., "3 days", "2 weeks"
    symptom_severity: str = Field(..., pattern="^(Mild|Moderate|Severe)$")
    
    # Optional vital signs
    temperature: Optional[float] = Field(None, ge=35.0, le=42.0)
    blood_pressure_systolic: Optional[int] = Field(None, ge=60, le=250)
    blood_pressure_diastolic: Optional[int] = Field(None, ge=40, le=150)
    heart_rate: Optional[int] = Field(None, ge=40, le=200)
    respiratory_rate: Optional[int] = Field(None, ge=8, le=40)
    oxygen_saturation: Optional[float] = Field(None, ge=70.0, le=100.0)
    
    # Additional context
    medical_history: Optional[str] = None
    current_medications: Optional[str] = None
    allergies: Optional[str] = None


class DiagnosisCreate(SymptomInput):
    """Schema for creating diagnosis"""
    patient_id: int
    appointment_id: Optional[int] = None


class RiskScoreResult(BaseModel):
    """Risk score calculation result"""
    risk_score: float = Field(..., ge=0, le=100)
    risk_category: str  # Emergency/High/Normal
    confidence_score: float = Field(..., ge=0, le=1)
    priority_level: str
    
    suggested_department: str
    suggested_department_code: str
    suggested_icd_codes: List[Dict[str, str]]
    
    ai_reasoning: str
    differential_diagnosis: List[Dict[str, str]]
    red_flags: List[str]
    
    recommended_actions: List[str]
    estimated_wait_time: Optional[str] = None


class DiagnosisResponse(BaseModel):
    """Schema for diagnosis response"""
    id: int
    patient_id: int
    appointment_id: Optional[int] = None
    
    chief_complaint: str
    symptoms: List[str]
    symptom_duration: str
    symptom_severity: str
    
    # Vital signs
    temperature: Optional[float] = None
    blood_pressure: Optional[str] = None
    heart_rate: Optional[int] = None
    respiratory_rate: Optional[int] = None
    oxygen_saturation: Optional[float] = None
    
    # AI Results
    risk_score: float
    risk_category: str
    confidence_score: Optional[float] = None
    
    suggested_department: Optional[str] = None
    suggested_department_code: Optional[str] = None
    suggested_icd_codes: Optional[List[Dict]] = None
    
    ai_reasoning: Optional[str] = None
    differential_diagnosis: Optional[List[Dict]] = None
    red_flags: Optional[List[str]] = None
    
    # Doctor info
    doctor_confirmed: bool
    doctor_diagnosis: Optional[str] = None
    
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatbotMessage(BaseModel):
    """Schema for chatbot conversation"""
    message: str
    sender: str = Field(..., pattern="^(user|bot)$")
    timestamp: datetime


class ChatbotRequest(BaseModel):
    """Schema for chatbot request"""
    patient_id: Optional[int] = None
    message: str
    conversation_history: Optional[List[ChatbotMessage]] = []


class ChatbotResponse(BaseModel):
    """Schema for chatbot response"""
    message: str
    follow_up_questions: Optional[List[str]] = None
    suggested_symptoms: Optional[List[str]] = None
    should_collect_vitals: bool = False
    ready_for_diagnosis: bool = False


class PreDiagnosisReport(BaseModel):
    """Complete pre-diagnosis report for doctor"""
    patient_info: Dict
    symptoms_summary: Dict
    vital_signs: Dict
    risk_assessment: RiskScoreResult
    conversation_summary: str
    timestamp: datetime
