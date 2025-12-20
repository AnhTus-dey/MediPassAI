"""
Dashboard API - Statistics and Monitoring
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Patient, Appointment, Diagnosis, AppointmentStatus

router = APIRouter()

@router.get("/stats")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    
    # Total patients
    total_patients = db.query(func.count(Patient.id)).scalar()
    
    # Total appointments today
    today = datetime.now().date()
    appointments_today = db.query(func.count(Appointment.id)).filter(
        func.date(Appointment.appointment_date) == today
    ).scalar()
    
    # Active appointments (waiting)
    active_appointments = db.query(func.count(Appointment.id)).filter(
        and_(
            Appointment.status.in_([AppointmentStatus.SCHEDULED, AppointmentStatus.CHECKED_IN]),
            func.date(Appointment.appointment_date) == today
        )
    ).scalar()
    
    # Emergency cases today
    emergency_count = db.query(func.count(Diagnosis.id)).filter(
        and_(
            func.date(Diagnosis.created_at) == today,
            Diagnosis.risk_score >= 80
        )
    ).scalar()
    
    # Average risk score today
    avg_risk = db.query(func.avg(Diagnosis.risk_score)).filter(
        func.date(Diagnosis.created_at) == today
    ).scalar() or 0
    
    return {
        "total_patients": total_patients,
        "appointments_today": appointments_today,
        "active_appointments": active_appointments,
        "emergency_cases_today": emergency_count,
        "average_risk_score": round(float(avg_risk), 2)
    }

@router.get("/queue")
async def get_queue_status(db: Session = Depends(get_db)):
    """Get current queue status by department"""
    
    today = datetime.now().date()
    
    # Get appointments by department
    queue_data = db.query(
        Appointment.department,
        func.count(Appointment.id).label('total'),
        func.sum(func.case((Appointment.priority == 'emergency', 1), else_=0)).label('emergency'),
        func.sum(func.case((Appointment.priority == 'high', 1), else_=0)).label('high'),
        func.sum(func.case((Appointment.priority == 'normal', 1), else_=0)).label('normal')
    ).filter(
        and_(
            func.date(Appointment.appointment_date) == today,
            Appointment.status.in_([AppointmentStatus.SCHEDULED, AppointmentStatus.CHECKED_IN])
        )
    ).group_by(Appointment.department).all()
    
    queues = []
    for dept, total, emergency, high, normal in queue_data:
        queues.append({
            "department": dept,
            "total_waiting": total or 0,
            "emergency_count": emergency or 0,
            "high_priority_count": high or 0,
            "normal_count": normal or 0,
            "estimated_wait_time": f"{(total or 0) * 15} minutes"
        })
    
    return {"queues": queues}

@router.get("/recent-patients")
async def get_recent_patients(limit: int = 10, db: Session = Depends(get_db)):
    """Get recently registered patients"""
    patients = db.query(Patient).order_by(
        Patient.created_at.desc()
    ).limit(limit).all()
    
    return {
        "patients": [
            {
                "id": p.id,
                "emr_number": p.emr_number,
                "full_name": p.full_name,
                "age": p.age,
                "created_at": p.created_at
            }
            for p in patients
        ]
    }
