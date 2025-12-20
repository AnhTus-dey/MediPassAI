"""
Department Model - Quản lý khoa/phòng
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Department(Base):
    """Hospital Department"""
    __tablename__ = "departments"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    department_code = Column(String(20), unique=True, index=True, nullable=False)
    department_name = Column(String(255), nullable=False)
    department_name_en = Column(String(255))  # English name
    
    # Details
    description = Column(Text)
    specialties = Column(Text)  # Các chuyên khoa con
    
    # Contact
    phone = Column(String(15))
    email = Column(String(255))
    location = Column(String(100))  # Tầng, khu vực
    
    # Capacity
    total_rooms = Column(Integer, default=0)
    total_beds = Column(Integer, default=0)
    available_beds = Column(Integer, default=0)
    
    # Operating Hours
    opening_hours = Column(Text)  # JSON: {"weekday": "7:00-20:00", "weekend": "8:00-17:00"}
    
    # Status
    is_active = Column(Boolean, default=True)
    is_emergency = Column(Boolean, default=False)  # Có phải khoa cấp cứu
    
    # Head of Department
    head_doctor_id = Column(Integer)
    head_doctor_name = Column(String(255))
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    doctors = relationship("Doctor", back_populates="department")
    rooms = relationship("Room", back_populates="department")
    appointments = relationship("Appointment", back_populates="department_rel")
    
    def __repr__(self):
        return f"<Department(code={self.department_code}, name={self.department_name})>"
