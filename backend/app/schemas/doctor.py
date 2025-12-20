"""
Doctor Pydantic Schemas
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


class DoctorBase(BaseModel):
    """Base doctor schema"""
    full_name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone_number: Optional[str] = Field(None, max_length=15)
    specialization: str = Field(..., max_length=100)
    title: Optional[str] = Field(None, max_length=50)
    license_number: Optional[str] = Field(None, max_length=50)


class DoctorCreate(DoctorBase):
    """Schema for creating doctor"""
    password: str = Field(..., min_length=8)
    doctor_id: str = Field(..., min_length=3, max_length=20)
    department_id: Optional[int] = None
    experience_years: Optional[int] = Field(None, ge=0)
    education: Optional[str] = None
    certifications: Optional[str] = None
    languages: Optional[str] = "Vietnamese"
    working_hours: Optional[str] = None
    max_patients_per_day: int = Field(default=30, ge=1, le=100)


class DoctorUpdate(BaseModel):
    """Schema for updating doctor"""
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    specialization: Optional[str] = None
    title: Optional[str] = None
    department_id: Optional[int] = None
    working_hours: Optional[str] = None
    max_patients_per_day: Optional[int] = None
    is_available: Optional[bool] = None
    avatar_url: Optional[str] = None


class DoctorResponse(DoctorBase):
    """Schema for doctor response"""
    id: int
    doctor_id: str
    department_id: Optional[int] = None
    experience_years: Optional[int] = None
    education: Optional[str] = None
    certifications: Optional[str] = None
    languages: Optional[str] = None
    working_hours: Optional[str] = None
    max_patients_per_day: int
    rating: float
    total_reviews: int
    total_patients_treated: int
    is_active: bool
    is_available: bool
    avatar_url: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class DoctorLogin(BaseModel):
    """Schema for doctor login"""
    doctor_id: str
    password: str


class DoctorSchedule(BaseModel):
    """Doctor schedule"""
    doctor_id: str
    date: str
    available_slots: List[str]
    booked_slots: List[str]
    total_patients: int


class DoctorStats(BaseModel):
    """Doctor statistics"""
    doctor_id: str
    total_patients_today: int
    total_patients_week: int
    total_patients_month: int
    average_rating: float
    total_appointments_today: int
    completed_appointments_today: int
