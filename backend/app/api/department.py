from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.schemas.department import DepartmentResponse, DepartmentStats
from app.models.department import Department
from app.models.doctor import Doctor
from app.models.appointment import Appointment
from datetime import datetime

router = APIRouter()

@router.get("/", response_model=list[DepartmentResponse])
async def get_departments(db: Session = Depends(get_db)):
    """Get all departments"""
    departments = db.query(Department).filter(Department.is_active == True).all()
    return departments

@router.get("/{department_id}", response_model=DepartmentResponse)
async def get_department(department_id: int, db: Session = Depends(get_db)):
    """Get department by ID"""
    dept = db.query(Department).filter(Department.id == department_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    return dept

@router.get("/{department_id}/stats", response_model=DepartmentStats)
async def get_department_stats(department_id: int, db: Session = Depends(get_db)):
    """Get department statistics"""
    dept = db.query(Department).filter(Department.id == department_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    
    total_doctors = db.query(Doctor).filter(Doctor.department_id == department_id).count()
    
    today = datetime.now().date()
    total_patients = db.query(Appointment).filter(
        Appointment.department_id == department_id,
        func.date(Appointment.appointment_date) == today
    ).count()
    
    occupancy_rate = (dept.total_beds - dept.available_beds) / dept.total_beds * 100 if dept.total_beds > 0 else 0
    
    return DepartmentStats(
        department_code=dept.department_code,
        department_name=dept.department_name,
        total_doctors=total_doctors,
        total_patients_today=total_patients,
        occupancy_rate=occupancy_rate,
        average_wait_time="30 minutes"
    )

@router.get("/{department_id}/doctors")
async def get_department_doctors(department_id: int, db: Session = Depends(get_db)):
    """Get doctors in department"""
    doctors = db.query(Doctor).filter(Doctor.department_id == department_id, Doctor.is_active == True).all()
    return [
        {
            "id": d.id,
            "doctor_id": d.doctor_id,
            "full_name": d.full_name,
            "specialization": d.specialization,
            "is_available": d.is_available,
            "rating": d.rating
        }
        for d in doctors
    ]
