from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from ..database import get_db
from ..models import Notification
from ..services.notification_service import notification_service

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


# Schemas
class NotificationCreate(BaseModel):
    patient_id: int
    notification_type: str
    message: str
    priority: str = "medium"
    channels: List[str] = ["email"]  # email, sms, zalo, push


class MultiChannelNotificationRequest(BaseModel):
    patient_id: int
    channels: List[str]  # ['email', 'sms', 'zalo', 'push']
    notification_type: str  # 'appointment_reminder', 'test_results', 'otp'
    data: dict


@router.post("/")
async def create_notification(
    notification: NotificationCreate,
    db: Session = Depends(get_db)
):
    """Create notification in database"""
    db_notification = Notification(
        patient_id=notification.patient_id,
        notification_type=notification.notification_type,
        message=notification.message,
        priority=notification.priority,
        is_read=False
    )
    db.add(db_notification)
    db.commit()
    db.refresh(db_notification)
    
    return {
        "id": db_notification.id,
        "message": "Notification created",
        "notification": db_notification
    }


@router.post("/send")
async def send_multi_channel_notification(
    request: MultiChannelNotificationRequest,
    db: Session = Depends(get_db)
):
    """
    Send notification via multiple channels (Email, SMS, Zalo, Push)
    """
    # Get patient info
    from ..models import Patient
    patient = db.query(Patient).filter(Patient.id == request.patient_id).first()
    
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Prepare recipient info
    recipient = {
        "email": patient.email,
        "phone": patient.phone_number,
        "zalo_id": getattr(patient, 'zalo_id', None),
        "device_token": getattr(patient, 'device_token', None)
    }
    
    # Send via all requested channels
    result = await notification_service.send_notification(
        channels=request.channels,
        recipient=recipient,
        notification_type=request.notification_type,
        data=request.data
    )
    
    # Save to database
    db_notification = Notification(
        patient_id=request.patient_id,
        notification_type=request.notification_type,
        message=request.data.get('body', request.data.get('message', '')),
        priority=request.data.get('priority', 'medium'),
        is_read=False
    )
    db.add(db_notification)
    db.commit()
    
    return {
        "success": result['success'],
        "channels": result['channels'],
        "notification_id": db_notification.id,
        "timestamp": result['timestamp']
    }


@router.post("/send-appointment-reminder/{appointment_id}")
async def send_appointment_reminder(
    appointment_id: int,
    channels: List[str] = ["email", "sms", "zalo"],
    db: Session = Depends(get_db)
):
    """Send appointment reminder via multiple channels"""
    from ..models import Appointment, Patient, Doctor
    
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    patient = db.query(Patient).filter(Patient.id == appointment.patient_id).first()
    doctor = db.query(Doctor).filter(Doctor.id == appointment.doctor_id).first()
    
    recipient = {
        "email": patient.email,
        "phone": patient.phone_number,
        "zalo_id": getattr(patient, 'zalo_id', None)
    }
    
    data = {
        "patient_name": patient.full_name,
        "doctor_name": doctor.full_name,
        "appointment_date": str(appointment.appointment_date),
        "appointment_time": str(appointment.appointment_time)
    }
    
    result = await notification_service.send_notification(
        channels=channels,
        recipient=recipient,
        notification_type="appointment_reminder",
        data=data
    )
    
    return result


@router.post("/send-test-results/{test_id}")
async def send_test_results_notification(
    test_id: int,
    channels: List[str] = ["email", "sms"],
    db: Session = Depends(get_db)
):
    """Send test results notification"""
    from ..models import LabTest, Patient
    
    lab_test = db.query(LabTest).filter(LabTest.id == test_id).first()
    if not lab_test:
        raise HTTPException(status_code=404, detail="Lab test not found")
    
    patient = db.query(Patient).filter(Patient.id == lab_test.patient_id).first()
    
    recipient = {
        "email": patient.email,
        "phone": patient.phone_number
    }
    
    data = {
        "patient_name": patient.full_name,
        "test_name": lab_test.test_name,
        "result_url": f"http://medipass.ai/lab-tests/{test_id}"
    }
    
    result = await notification_service.send_notification(
        channels=channels,
        recipient=recipient,
        notification_type="test_results",
        data=data
    )
    
    return result


@router.post("/send-otp")
async def send_otp(
    phone_number: str,
    otp_code: str,
    db: Session = Depends(get_db)
):
    """Send OTP via SMS"""
    from ..services.notification_service import SMSService
    
    sms_service = SMSService()
    result = await sms_service.send_otp_sms(phone_number, otp_code)
    
    return result


@router.get("/patient/{patient_id}")
async def get_patient_notifications(
    patient_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get all notifications for a patient"""
    notifications = db.query(Notification).filter(
        Notification.patient_id == patient_id
    ).order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()
    
    return notifications


@router.put("/{notification_id}/read")
async def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Mark notification as read"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.is_read = True
    db.commit()
    
    return {"message": "Notification marked as read"}


@router.get("/unread-count/patient/{patient_id}")
async def get_unread_count(
    patient_id: int,
    db: Session = Depends(get_db)
):
    """Get unread notification count for patient"""
    count = db.query(Notification).filter(
        Notification.patient_id == patient_id,
        Notification.is_read == False
    ).count()
    
    return {"unread_count": count}


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Delete notification"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    db.delete(notification)
    db.commit()
    
    return {"message": "Notification deleted"}
