"""
Appointment Model - Quản lý lịch hẹn khám
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum
from app.database import Base


class AppointmentStatus(str, Enum):
    """Appointment status enum"""
    SCHEDULED = "scheduled"
    CHECKED_IN = "checked_in"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class Priority(str, Enum):
    """Priority level based on Risk Score"""
    EMERGENCY = "emergency"      # Risk > 80
    HIGH = "high"                # Risk 60-80
    NORMAL = "normal"            # Risk < 60


class Appointment(Base):
    """Appointment/Visit Record"""
    __tablename__ = "appointments"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), index=True)
    
    # Appointment Details
    appointment_number = Column(String(20), unique=True, index=True)  # Số phiếu khám
    appointment_date = Column(DateTime, nullable=False, index=True)
    check_in_time = Column(DateTime)
    check_out_time = Column(DateTime)
    
    # Department & Doctor
    department = Column(String(100), nullable=False)  # Khoa khám
    department_code = Column(String(20))
    doctor_name = Column(String(255))
    doctor_id = Column(String(20))
    room_number = Column(String(20))
    
    # Status & Priority
    status = Column(SQLEnum(AppointmentStatus), default=AppointmentStatus.SCHEDULED, index=True)
    priority = Column(SQLEnum(Priority), default=Priority.NORMAL, index=True)
    queue_number = Column(Integer)  # Số thứ tự
    
    # Notes
    reason_for_visit = Column(Text)  # Lý do khám
    chief_complaint = Column(Text)  # Triệu chứng chính
    notes = Column(Text)  # Ghi chú của bác sĩ
    
    # Prescription & Results
    diagnosis_result = Column(Text)  # Kết quả chẩn đoán
    prescription = Column(Text)  # Đơn thuốc
    lab_tests = Column(Text)  # Xét nghiệm chỉ định
    next_appointment = Column(DateTime)  # Lịch tái khám
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")
    department_rel = relationship("Department", back_populates="appointments")
    diagnosis = relationship("Diagnosis", back_populates="appointment", uselist=False)
    
    def __repr__(self):
        return f"<Appointment(id={self.appointment_number}, patient_id={self.patient_id})>"
    
    @property
    def duration_minutes(self):
        """Calculate appointment duration"""
        if self.check_in_time and self.check_out_time:
            delta = self.check_out_time - self.check_in_time
            return int(delta.total_seconds() / 60)
        return None
    
    @property
    def is_completed(self):
        """Check if appointment is completed"""
        return self.status == AppointmentStatus.COMPLETED
    
    @property
    def is_active(self):
        """Check if appointment is active (not completed/cancelled)"""
        return self.status not in [
            AppointmentStatus.COMPLETED,
            AppointmentStatus.CANCELLED,
            AppointmentStatus.NO_SHOW
        ]
