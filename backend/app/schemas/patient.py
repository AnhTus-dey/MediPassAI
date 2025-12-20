"""
Patient Pydantic Schemas for API validation
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import date, datetime


class PatientBase(BaseModel):
    """Base patient schema"""
    citizen_id: str = Field(..., min_length=9, max_length=12)
    full_name: str = Field(..., min_length=1, max_length=255)
    date_of_birth: date
    gender: str = Field(..., pattern="^(Male|Female|Other)$")
    phone_number: Optional[str] = Field(None, max_length=15)
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    province: Optional[str] = None
    district: Optional[str] = None
    ward: Optional[str] = None


class PatientCreate(PatientBase):
    """Schema for creating new patient"""
    insurance_number: Optional[str] = Field(None, max_length=20)
    insurance_valid_from: Optional[date] = None
    insurance_valid_to: Optional[date] = None
    insurance_type: Optional[str] = None
    blood_type: Optional[str] = None
    height: Optional[float] = Field(None, gt=0, le=300)
    weight: Optional[float] = Field(None, gt=0, le=500)
    allergies: Optional[str] = None
    chronic_diseases: Optional[str] = None


class PatientUpdate(BaseModel):
    """Schema for updating patient"""
    phone_number: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    province: Optional[str] = None
    district: Optional[str] = None
    ward: Optional[str] = None
    blood_type: Optional[str] = None
    height: Optional[float] = Field(None, gt=0, le=300)
    weight: Optional[float] = Field(None, gt=0, le=500)
    allergies: Optional[str] = None
    chronic_diseases: Optional[str] = None


class PatientResponse(PatientBase):
    """Schema for patient response"""
    id: int
    emr_number: str
    insurance_number: Optional[str] = None
    insurance_valid_from: Optional[date] = None
    insurance_valid_to: Optional[date] = None
    insurance_type: Optional[str] = None
    blood_type: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    allergies: Optional[str] = None
    chronic_diseases: Optional[str] = None
    ekyc_verified: bool
    ekyc_verified_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    age: int
    bmi: Optional[float] = None
    has_valid_insurance: bool
    
    class Config:
        from_attributes = True


class PatientSearch(BaseModel):
    """Schema for searching patients"""
    citizen_id: Optional[str] = None
    emr_number: Optional[str] = None
    insurance_number: Optional[str] = None
    phone_number: Optional[str] = None
    full_name: Optional[str] = None


class eKYCRequest(BaseModel):
    """Schema for eKYC request"""
    citizen_id_image: str  # Base64 encoded image
    face_image: str  # Base64 encoded image
    insurance_card_image: Optional[str] = None  # Base64 encoded


class eKYCResponse(BaseModel):
    """Schema for eKYC response"""
    success: bool
    patient_id: Optional[int] = None
    emr_number: Optional[str] = None
    message: str
    citizen_id: Optional[str] = None
    full_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    ekyc_confidence: Optional[float] = None
