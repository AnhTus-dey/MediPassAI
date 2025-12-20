"""
User Model - Multi-role authentication system
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum as SQLEnum
from datetime import datetime
from enum import Enum
from app.database import Base


class UserRole(str, Enum):
    """User role enum"""
    ADMIN = "admin"
    DOCTOR = "doctor"
    PATIENT = "patient"


class User(Base):
    """User Account - Unified authentication"""
    __tablename__ = "users"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Authentication
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    
    # Profile
    full_name = Column(String(255), nullable=False)
    phone_number = Column(String(15))
    
    # Role & References
    role = Column(SQLEnum(UserRole), nullable=False, index=True)
    patient_id = Column(Integer)  # FK to patients.id
    doctor_id = Column(Integer)   # FK to doctors.id
    
    # Status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    def __repr__(self):
        return f"<User(email={self.email}, role={self.role})>"
