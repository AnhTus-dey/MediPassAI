"""
Appointment Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AppointmentCreate(BaseModel):
    """Schema for creating appointment"""
    patient_id: int
    appointment_date: datetime
    department: str
    department_code: Optional[str] = None
    reason_for_visit: str
    chief_complaint: Optional[str] = None
    priority: str = Field(default="normal", pattern="^(emergency|high|normal)$")


class AppointmentUpdate(BaseModel):
    """Schema for updating appointment"""
    status: Optional[str] = None
    doctor_name: Optional[str] = None
    doctor_id: Optional[str] = None
    room_number: Optional[str] = None
    queue_number: Optional[int] = None
    notes: Optional[str] = None
    diagnosis_result: Optional[str] = None
    prescription: Optional[str] = None
    lab_tests: Optional[str] = None
    next_appointment: Optional[datetime] = None


class AppointmentResponse(BaseModel):
    """Schema for appointment response"""
    id: int
    appointment_number: str
    patient_id: int
    
    appointment_date: datetime
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None
    
    department: str
    department_code: Optional[str] = None
    doctor_name: Optional[str] = None
    doctor_id: Optional[str] = None
    room_number: Optional[str] = None
    
    status: str
    priority: str
    queue_number: Optional[int] = None
    
    reason_for_visit: Optional[str] = None
    chief_complaint: Optional[str] = None
    notes: Optional[str] = None
    
    diagnosis_result: Optional[str] = None
    prescription: Optional[str] = None
    lab_tests: Optional[str] = None
    next_appointment: Optional[datetime] = None
    
    duration_minutes: Optional[int] = None
    is_completed: bool
    is_active: bool
    
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AppointmentWithPatient(AppointmentResponse):
    """Appointment with patient details"""
    patient_name: str
    patient_age: int
    patient_phone: Optional[str] = None


class QueueStatus(BaseModel):
    """Current queue status"""
    department: str
    total_waiting: int
    current_queue_number: int
    estimated_wait_time: str
    emergency_count: int
    high_priority_count: int
    normal_count: int
