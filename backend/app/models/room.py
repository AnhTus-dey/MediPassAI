"""
Room & Bed Model - Quản lý phòng và giường bệnh
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum
from app.database import Base


class RoomType(str, Enum):
    """Room type enum"""
    EXAMINATION = "examination"  # Phòng khám
    EMERGENCY = "emergency"      # Phòng cấp cứu
    ICU = "icu"                  # Phòng ICU
    WARD = "ward"                # Phòng bệnh thường
    VIP = "vip"                  # Phòng VIP
    SURGERY = "surgery"          # Phòng mổ
    LAB = "lab"                  # Phòng xét nghiệm
    IMAGING = "imaging"          # Phòng chụp chiếu


class Room(Base):
    """Hospital Room"""
    __tablename__ = "rooms"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    room_number = Column(String(20), unique=True, index=True, nullable=False)
    room_name = Column(String(255))
    room_type = Column(SQLEnum(RoomType), nullable=False, index=True)
    
    # Department
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False, index=True)
    
    # Location
    floor = Column(Integer)
    building = Column(String(50))
    
    # Capacity
    total_beds = Column(Integer, default=1)
    available_beds = Column(Integer, default=1)
    
    # Facilities
    has_ventilator = Column(Boolean, default=False)
    has_monitor = Column(Boolean, default=False)
    has_bathroom = Column(Boolean, default=True)
    has_air_conditioning = Column(Boolean, default=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_occupied = Column(Boolean, default=False)
    is_under_maintenance = Column(Boolean, default=False)
    
    # Current Usage
    current_doctor_id = Column(Integer, ForeignKey("doctors.id"))
    current_patient_id = Column(Integer, ForeignKey("patients.id"))
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    department = relationship("Department", back_populates="rooms")
    beds = relationship("Bed", back_populates="room", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Room(number={self.room_number}, type={self.room_type})>"


class BedStatus(str, Enum):
    """Bed status enum"""
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    RESERVED = "reserved"
    CLEANING = "cleaning"
    MAINTENANCE = "maintenance"


class Bed(Base):
    """Hospital Bed"""
    __tablename__ = "beds"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    bed_number = Column(String(20), unique=True, index=True, nullable=False)
    bed_label = Column(String(50))  # A, B, C...
    
    # Room
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False, index=True)
    
    # Status
    status = Column(SQLEnum(BedStatus), default=BedStatus.AVAILABLE, index=True)
    
    # Current Patient
    patient_id = Column(Integer, ForeignKey("patients.id"), index=True)
    admission_date = Column(DateTime)
    
    # Bed Features
    is_electric = Column(Boolean, default=False)  # Giường điều chỉnh điện
    has_side_rails = Column(Boolean, default=True)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    room = relationship("Room", back_populates="beds")
    patient = relationship("Patient", foreign_keys=[patient_id])
    
    def __repr__(self):
        return f"<Bed(number={self.bed_number}, status={self.status})>"
