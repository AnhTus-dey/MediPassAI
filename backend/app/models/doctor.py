"""
Doctor Model - Quản lý bác sĩ
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Doctor(Base):
    """Doctor Information"""
    __tablename__ = "doctors"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    doctor_id = Column(String(20), unique=True, index=True, nullable=False)  # Mã bác sĩ
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True)
    phone_number = Column(String(15))
    
    # Professional Info
    specialization = Column(String(100), nullable=False)  # Chuyên khoa
    title = Column(String(50))  # Chức danh: Bác sĩ, ThS, PGS, GS
    license_number = Column(String(50), unique=True)  # Số chứng chỉ hành nghề
    experience_years = Column(Integer)  # Số năm kinh nghiệm
    
    # Department
    department_id = Column(Integer, ForeignKey("departments.id"), index=True)
    
    # Work Schedule
    working_hours = Column(Text)  # JSON format: {"monday": "8:00-17:00", ...}
    max_patients_per_day = Column(Integer, default=30)
    consultation_duration = Column(Integer, default=15)  # Phút/bệnh nhân
    
    # Qualifications
    education = Column(Text)  # Bằng cấp
    certifications = Column(Text)  # Chứng chỉ
    languages = Column(String(100))  # Ngôn ngữ: Vietnamese, English
    
    # Rating
    rating = Column(Float, default=0.0)  # 0-5 stars
    total_reviews = Column(Integer, default=0)
    total_patients_treated = Column(Integer, default=0)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_available = Column(Boolean, default=True)  # Có sẵn sàng khám không
    avatar_url = Column(String(500))
    
    # Authentication
    password_hash = Column(String(255))  # Hashed password
    last_login = Column(DateTime)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    department = relationship("Department", back_populates="doctors")
    appointments = relationship("Appointment", back_populates="doctor")
    prescriptions = relationship("Prescription", back_populates="doctor")
    
    def __repr__(self):
        return f"<Doctor(id={self.doctor_id}, name={self.full_name})>"
    
    @property
    def full_title(self):
        """Get full title with name"""
        return f"{self.title}. {self.full_name}" if self.title else self.full_name
