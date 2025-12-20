"""
Lab Test Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class LabTestTypeResponse(BaseModel):
    """Lab test type response"""
    id: int
    test_code: str
    test_name: str
    category: Optional[str] = None
    description: Optional[str] = None
    sample_type: Optional[str] = None
    preparation_instructions: Optional[str] = None
    processing_time: Optional[str] = None
    price: Optional[float] = None
    normal_range_min: Optional[float] = None
    normal_range_max: Optional[float] = None
    unit: Optional[str] = None
    
    class Config:
        from_attributes = True


class LabTestCreate(BaseModel):
    """Create lab test order"""
    patient_id: int
    doctor_id: int
    appointment_id: Optional[int] = None
    test_type_id: int
    clinical_info: Optional[str] = None


class LabTestUpdate(BaseModel):
    """Update lab test"""
    status: Optional[str] = None
    sample_collected: Optional[bool] = None
    sample_collection_date: Optional[datetime] = None
    result_value: Optional[str] = None
    result_interpretation: Optional[str] = None
    result_note: Optional[str] = None
    is_critical: Optional[bool] = None


class LabTestResultUpdate(BaseModel):
    """Update lab test result"""
    result_value: str
    result_unit: Optional[str] = None
    result_interpretation: str = Field(..., pattern="^(Normal|High|Low|Critical)$")
    result_note: Optional[str] = None
    detailed_results: Optional[Dict] = None
    is_critical: bool = False
    tested_by: str


class LabTestResponse(BaseModel):
    """Lab test response"""
    id: int
    test_number: str
    patient_id: int
    doctor_id: int
    test_type_id: int
    test_name: str
    order_date: datetime
    clinical_info: Optional[str] = None
    sample_collected: bool
    sample_collection_date: Optional[datetime] = None
    status: str
    result_value: Optional[str] = None
    result_unit: Optional[str] = None
    result_interpretation: Optional[str] = None
    result_note: Optional[str] = None
    is_critical: bool
    report_url: Optional[str] = None
    price: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class LabTestSummary(BaseModel):
    """Lab test summary for lists"""
    id: int
    test_number: str
    test_name: str
    order_date: datetime
    status: str
    result_interpretation: Optional[str] = None
    is_critical: bool
