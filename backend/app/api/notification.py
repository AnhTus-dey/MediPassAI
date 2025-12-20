"""
Notification API Endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.notification import Notification, NotificationStatus, NotificationType

router = APIRouter()

@router.post("/")
async def send_notification(
    patient_id: int = None,
    doctor_id: int = None,
    type: str = "in_app",
    category: str = "general",
    title: str = "",
    message: str = "",
    db: Session = Depends(get_db)
):
    """Send notification"""
    notification = Notification(
        patient_id=patient_id,
        doctor_id=doctor_id,
        type=NotificationType(type),
        category=category,
        title=title,
        message=message,
        status=NotificationStatus.SENT
    )
    
    db.add(notification)
    db.commit()
    
    return {"message": "Notification sent", "id": notification.id}

@router.get("/patient/{patient_id}")
async def get_patient_notifications(patient_id: int, db: Session = Depends(get_db)):
    """Get patient notifications"""
    notifications = db.query(Notification).filter(
        Notification.patient_id == patient_id
    ).order_by(Notification.created_at.desc()).limit(50).all()
    
    return [
        {
            "id": n.id,
            "type": n.type.value,
            "category": n.category.value,
            "title": n.title,
            "message": n.message,
            "status": n.status.value,
            "created_at": n.created_at,
            "read_at": n.read_at
        }
        for n in notifications
    ]

@router.put("/{notification_id}/read")
async def mark_as_read(notification_id: int, db: Session = Depends(get_db)):
    """Mark notification as read"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.status = NotificationStatus.READ
    notification.read_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Marked as read"}

@router.get("/unread-count/patient/{patient_id}")
async def get_unread_count(patient_id: int, db: Session = Depends(get_db)):
    """Get unread notification count"""
    count = db.query(Notification).filter(
        Notification.patient_id == patient_id,
        Notification.status != NotificationStatus.READ
    ).count()
    
    return {"unread_count": count}
