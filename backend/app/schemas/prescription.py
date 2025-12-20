"""
Prescription Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MedicineBase(BaseModel):
    """Base medicine schema"""
    medicine_name: str
    generic_name: Optional[str] = None
    strength: Optional[str] = None
    unit: Optional[str] = None


class MedicineCreate(MedicineBase):
    """Create medicine"""
    medicine_code: str
    category: Optional[str] = None
    type: Optional[str] = None
    route: Optional[str] = None
    unit_price: Optional[float] = None
    manufacturer: Optional[str] = None


class MedicineResponse(MedicineBase):
    """Medicine response"""
    id: int
    medicine_code: str
    category: Optional[str] = None
    type: Optional[str] = None
    route: Optional[str] = None
    unit_price: Optional[float] = None
    current_stock: int
    is_active: bool
    
    class Config:
        from_attributes = True


class PrescriptionItemCreate(BaseModel):
    """Prescription item"""
    medicine_id: int
    quantity: int = Field(..., ge=1)
    dosage: str = Field(..., min_length=1)
    frequency: Optional[str] = None
    duration: Optional[str] = None
    timing: Optional[str] = None
    special_instructions: Optional[str] = None


class PrescriptionItemResponse(BaseModel):
    """Prescription item response"""
    id: int
    medicine_id: int
    medicine_name: str
    quantity: int
    dosage: str
    frequency: Optional[str] = None
    duration: Optional[str] = None
    timing: Optional[str] = None
    special_instructions: Optional[str] = None
    unit_price: Optional[float] = None
    total_price: Optional[float] = None
    
    class Config:
        from_attributes = True


class PrescriptionCreate(BaseModel):
    """Create prescription"""
    patient_id: int
    doctor_id: int
    appointment_id: Optional[int] = None
    diagnosis_id: Optional[int] = None
    diagnosis_text: str = Field(..., min_length=1)
    icd_code: Optional[str] = None
    general_instructions: Optional[str] = None
    follow_up_date: Optional[datetime] = None
    items: List[PrescriptionItemCreate] = Field(..., min_items=1)


class PrescriptionUpdate(BaseModel):
    """Update prescription"""
    status: Optional[str] = None
    dispensed_at: Optional[datetime] = None
    dispensed_by: Optional[str] = None


class PrescriptionResponse(BaseModel):
    """Prescription response"""
    id: int
    prescription_number: str
    patient_id: int
    doctor_id: int
    appointment_id: Optional[int] = None
    diagnosis_text: str
    icd_code: Optional[str] = None
    prescription_date: datetime
    valid_until: Optional[datetime] = None
    general_instructions: Optional[str] = None
    follow_up_date: Optional[datetime] = None
    status: str
    total_amount: float
    insurance_coverage: float
    patient_payment: float
    items: List[PrescriptionItemResponse]
    created_at: datetime
    
    class Config:
        from_attributes = True


class PrescriptionSummary(BaseModel):
    """Prescription summary for lists"""
    id: int
    prescription_number: str
    prescription_date: datetime
    doctor_name: str
    total_amount: float
    status: str
    total_items: int
