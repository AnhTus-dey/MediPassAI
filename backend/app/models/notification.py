"""
Notification Model - Quản lý thông báo (SMS, Zalo, Email, Push)
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum
from app.database import Base


class NotificationType(str, Enum):
    """Notification type enum"""
    SMS = "sms"
    EMAIL = "email"
    PUSH = "push"
    ZALO = "zalo"
    IN_APP = "in_app"


class NotificationStatus(str, Enum):
    """Notification status enum"""
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    READ = "read"


class NotificationCategory(str, Enum):
    """Notification category enum"""
    APPOINTMENT = "appointment"
    PRESCRIPTION = "prescription"
    LAB_RESULT = "lab_result"
    IMAGING_RESULT = "imaging_result"
    PAYMENT = "payment"
    REMINDER = "reminder"
    EMERGENCY = "emergency"
    GENERAL = "general"


class Notification(Base):
    """Notification/Alert"""
    __tablename__ = "notifications"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Recipients
    patient_id = Column(Integer, ForeignKey("patients.id"), index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), index=True)
    
    # Notification Type & Category
    type = Column(SQLEnum(NotificationType), nullable=False, index=True)
    category = Column(SQLEnum(NotificationCategory), nullable=False, index=True)
    
    # Content
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    
    # Rich Content
    data = Column(JSON)  # Additional data (appointment_id, prescription_id...)
    action_url = Column(String(500))  # Deep link or URL
    image_url = Column(String(500))
    
    # Delivery Details
    recipient_phone = Column(String(15))
    recipient_email = Column(String(255))
    recipient_zalo_id = Column(String(100))
    recipient_device_token = Column(String(255))  # For push notifications
    
    # Status
    status = Column(SQLEnum(NotificationStatus), default=NotificationStatus.PENDING, index=True)
    
    # Timestamps
    scheduled_at = Column(DateTime)  # When to send
    sent_at = Column(DateTime)
    delivered_at = Column(DateTime)
    read_at = Column(DateTime)
    failed_at = Column(DateTime)
    
    # Retry Logic
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    last_retry_at = Column(DateTime)
    
    # Error Info
    error_message = Column(Text)
    error_code = Column(String(50))
    
    # Provider Info
    provider = Column(String(50))  # Twilio, SendGrid, Firebase, Zalo...
    provider_message_id = Column(String(100))
    provider_response = Column(JSON)
    
    # Priority
    priority = Column(String(20), default='normal')  # low, normal, high, urgent
    
    # Expiry
    expires_at = Column(DateTime)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(255))
    
    # Relationships
    patient = relationship("Patient", foreign_keys=[patient_id])
    doctor = relationship("Doctor", foreign_keys=[doctor_id])
    
    def __repr__(self):
        return f"<Notification(id={self.id}, type={self.type}, status={self.status})>"
    
    @property
    def is_delivered(self):
        """Check if notification was delivered"""
        return self.status in [NotificationStatus.DELIVERED, NotificationStatus.READ]
    
    @property
    def is_read(self):
        """Check if notification was read"""
        return self.status == NotificationStatus.READ


class NotificationTemplate(Base):
    """Notification Template"""
    __tablename__ = "notification_templates"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Template Info
    template_code = Column(String(50), unique=True, index=True, nullable=False)
    template_name = Column(String(255), nullable=False)
    
    # Category
    category = Column(SQLEnum(NotificationCategory), nullable=False)
    
    # Content Templates (with placeholders)
    sms_template = Column(Text)  # "Your appointment at {hospital} on {date} at {time}"
    email_subject = Column(String(255))
    email_template = Column(Text)
    push_title = Column(String(255))
    push_body = Column(Text)
    zalo_template = Column(Text)
    
    # Settings
    is_active = Column(Boolean, default=True)
    default_type = Column(SQLEnum(NotificationType))
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<NotificationTemplate(code={self.template_code}, name={self.template_name})>"
