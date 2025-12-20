from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DepartmentResponse(BaseModel):
    id: int
    department_code: str
    department_name: str
    description: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    total_rooms: int
    total_beds: int
    available_beds: int
    is_active: bool
    
    class Config:
        from_attributes = True

class DepartmentStats(BaseModel):
    department_code: str
    department_name: str
    total_doctors: int
    total_patients_today: int
    occupancy_rate: float
    average_wait_time: str
