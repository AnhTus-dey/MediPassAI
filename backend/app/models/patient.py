"""
Patient EMR (Electronic Medical Record) Model
"""
from sqlalchemy import Column, Integer, String, DateTime, Date, Text, Boolean, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Patient(Base):
    """Patient Electronic Medical Record"""
    __tablename__ = "patients"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information (from eKYC/CCCD)
    citizen_id = Column(String(12), unique=True, index=True, nullable=False)  # CCCD number
    full_name = Column(String(255), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    gender = Column(String(10), nullable=False)  # Male/Female/Other
    
    # Contact Information
    phone_number = Column(String(15), index=True)
    email = Column(String(255))
    address = Column(Text)
    province = Column(String(100))
    district = Column(String(100))
    ward = Column(String(100))
    
    # Health Insurance
    insurance_number = Column(String(20), index=True)  # Mã BHYT
    insurance_valid_from = Column(Date)
    insurance_valid_to = Column(Date)
    insurance_type = Column(String(50))  # Type of insurance
    
    # Medical Information
    blood_type = Column(String(5))  # A+, B+, O+, AB+, etc.
    height = Column(Float)  # in cm
    weight = Column(Float)  # in kg
    allergies = Column(Text)  # Drug allergies, food allergies
    chronic_diseases = Column(Text)  # Chronic conditions
    
    # eKYC/Face Recognition
    face_image_url = Column(String(500))  # URL to stored face image
    face_encoding = Column(Text)  # Face encoding for recognition
    ekyc_verified = Column(Boolean, default=False)
    ekyc_verified_at = Column(DateTime)
    
    # System Fields
    emr_number = Column(String(20), unique=True, index=True)  # EMR unique ID
    qr_code_data = Column(Text)  # QR code for quick access
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    appointments = relationship("Appointment", back_populates="patient", cascade="all, delete-orphan")
    diagnoses = relationship("Diagnosis", back_populates="patient", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Patient(emr={self.emr_number}, name={self.full_name})>"
    
    @property
    def age(self):
        """Calculate patient age"""
        today = datetime.now().date()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )
    
    @property
    def bmi(self):
        """Calculate BMI if height and weight available"""
        if self.height and self.weight:
            height_m = self.height / 100
            return round(self.weight / (height_m ** 2), 2)
        return None
    
    def has_valid_insurance(self):
        """Check if insurance is currently valid"""
        if not self.insurance_valid_to:
            return False
        return datetime.now().date() <= self.insurance_valid_to
