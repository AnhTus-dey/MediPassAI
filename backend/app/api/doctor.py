"""
Doctor API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date

from app.database import get_db
from app.schemas.doctor import (
    DoctorCreate, DoctorUpdate, DoctorResponse, 
    DoctorLogin, DoctorSchedule, DoctorStats
)
from app.models.doctor import Doctor
from app.models.appointment import Appointment

router = APIRouter()


@router.post("/", response_model=DoctorResponse, status_code=201)
async def create_doctor(doctor: DoctorCreate, db: Session = Depends(get_db)):
    """Create new doctor"""
    # Check if doctor_id already exists
    existing = db.query(Doctor).filter(Doctor.doctor_id == doctor.doctor_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Doctor ID already exists")
    
    # Create doctor
    db_doctor = Doctor(**doctor.dict(exclude={'password'}))
    # TODO: Hash password properly
    db_doctor.password_hash = f"hashed_{doctor.password}"
    
    db.add(db_doctor)
    db.commit()
    db.refresh(db_doctor)
    
    return db_doctor


@router.get("/", response_model=List[DoctorResponse])
async def get_doctors(
    skip: int = 0,
    limit: int = 20,
    specialization: Optional[str] = None,
    department_id: Optional[int] = None,
    is_available: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get list of doctors with filters"""
    query = db.query(Doctor).filter(Doctor.is_active == True)
    
    if specialization:
        query = query.filter(Doctor.specialization.contains(specialization))
    if department_id:
        query = query.filter(Doctor.department_id == department_id)
    if is_available is not None:
        query = query.filter(Doctor.is_available == is_available)
    
    doctors = query.offset(skip).limit(limit).all()
    return doctors


@router.get("/{doctor_id}", response_model=DoctorResponse)
async def get_doctor(doctor_id: str, db: Session = Depends(get_db)):
    """Get doctor by ID"""
    doctor = db.query(Doctor).filter(Doctor.doctor_id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor


@router.put("/{doctor_id}", response_model=DoctorResponse)
async def update_doctor(
    doctor_id: str,
    doctor_update: DoctorUpdate,
    db: Session = Depends(get_db)
):
    """Update doctor information"""
    doctor = db.query(Doctor).filter(Doctor.doctor_id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Update fields
    for field, value in doctor_update.dict(exclude_unset=True).items():
        setattr(doctor, field, value)
    
    db.commit()
    db.refresh(doctor)
    return doctor


@router.delete("/{doctor_id}")
async def delete_doctor(doctor_id: str, db: Session = Depends(get_db)):
    """Soft delete doctor (set is_active = False)"""
    doctor = db.query(Doctor).filter(Doctor.doctor_id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    doctor.is_active = False
    db.commit()
    
    return {"message": "Doctor deactivated successfully"}


@router.post("/login")
async def doctor_login(login: DoctorLogin, db: Session = Depends(get_db)):
    """Doctor login"""
    doctor = db.query(Doctor).filter(Doctor.doctor_id == login.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # TODO: Verify password hash properly
    if doctor.password_hash != f"hashed_{login.password}":
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Update last login
    doctor.last_login = datetime.utcnow()
    db.commit()
    
    return {
        "access_token": f"doctor_token_{doctor.doctor_id}",
        "token_type": "bearer",
        "doctor_id": doctor.doctor_id,
        "full_name": doctor.full_name,
        "specialization": doctor.specialization
    }


@router.get("/{doctor_id}/schedule", response_model=DoctorSchedule)
async def get_doctor_schedule(
    doctor_id: str,
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    db: Session = Depends(get_db)
):
    """Get doctor's schedule for a specific date"""
    doctor = db.query(Doctor).filter(Doctor.doctor_id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Parse date
    target_date = datetime.strptime(date, "%Y-%m-%d").date() if date else datetime.now().date()
    
    # Get appointments for that date
    appointments = db.query(Appointment).filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date >= datetime.combine(target_date, datetime.min.time()),
        Appointment.appointment_date < datetime.combine(target_date, datetime.max.time())
    ).all()
    
    # Mock available slots (9:00 - 17:00, every 30 mins)
    all_slots = [f"{h:02d}:{m:02d}" for h in range(9, 17) for m in [0, 30]]
    booked_slots = [apt.appointment_date.strftime("%H:%M") for apt in appointments]
    available_slots = [slot for slot in all_slots if slot not in booked_slots]
    
    return DoctorSchedule(
        doctor_id=doctor_id,
        date=str(target_date),
        available_slots=available_slots,
        booked_slots=booked_slots,
        total_patients=len(appointments)
    )


@router.get("/{doctor_id}/stats", response_model=DoctorStats)
async def get_doctor_stats(doctor_id: str, db: Session = Depends(get_db)):
    """Get doctor statistics"""
    doctor = db.query(Doctor).filter(Doctor.doctor_id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    today = datetime.now().date()
    
    # Today's appointments
    appointments_today = db.query(Appointment).filter(
        Appointment.doctor_id == doctor.id,
        func.date(Appointment.appointment_date) == today
    ).all()
    
    # Week's patients
    week_start = today - timedelta(days=today.weekday())
    patients_week = db.query(Appointment).filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date >= datetime.combine(week_start, datetime.min.time())
    ).count()
    
    return DoctorStats(
        doctor_id=doctor_id,
        total_patients_today=len(appointments_today),
        total_patients_week=patients_week,
        total_patients_month=doctor.total_patients_treated,
        average_rating=doctor.rating,
        total_appointments_today=len(appointments_today),
        completed_appointments_today=sum(1 for a in appointments_today if a.is_completed)
    )


@router.get("/search/by-name")
async def search_doctors_by_name(
    name: str = Query(..., min_length=2),
    db: Session = Depends(get_db)
):
    """Search doctors by name"""
    doctors = db.query(Doctor).filter(
        Doctor.full_name.contains(name),
        Doctor.is_active == True
    ).limit(10).all()
    
    return [
        {
            "id": d.id,
            "doctor_id": d.doctor_id,
            "full_name": d.full_name,
            "specialization": d.specialization,
            "rating": d.rating
        }
        for d in doctors
    ]
