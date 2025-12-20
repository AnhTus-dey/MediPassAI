"""
Medical Imaging Model - Quản lý hình ảnh y khoa (X-ray, CT, MRI...)
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class ImagingType(Base):
    """Medical Imaging Type"""
    __tablename__ = "imaging_types"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    imaging_code = Column(String(50), unique=True, index=True, nullable=False)
    imaging_name = Column(String(255), nullable=False)
    
    # Category
    category = Column(String(100))  # X-Ray, CT, MRI, Ultrasound, etc.
    
    # Details
    description = Column(Text)
    body_part = Column(String(100))  # Bộ phận: Ngực, Đầu, Bụng...
    
    # Preparation
    preparation_required = Column(Boolean, default=False)
    preparation_instructions = Column(Text)
    
    # Contrast
    requires_contrast = Column(Boolean, default=False)
    contrast_type = Column(String(100))
    
    # Duration & Safety
    estimated_duration = Column(String(50))  # 15 phút, 30 phút...
    radiation_dose = Column(String(50))  # Liều bức xạ (nếu có)
    
    # Pricing
    price = Column(Float)
    insurance_covered = Column(Boolean, default=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    imaging_orders = relationship("MedicalImaging", back_populates="imaging_type")
    
    def __repr__(self):
        return f"<ImagingType(code={self.imaging_code}, name={self.imaging_name})>"


class MedicalImaging(Base):
    """Medical Imaging Order & Result"""
    __tablename__ = "medical_imagings"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Imaging Number
    imaging_number = Column(String(50), unique=True, index=True, nullable=False)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), index=True)
    imaging_type_id = Column(Integer, ForeignKey("imaging_types.id"), nullable=False, index=True)
    
    # Order Details
    order_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    ordered_by = Column(String(255))  # Bác sĩ chỉ định
    clinical_indication = Column(Text, nullable=False)  # Chỉ định lâm sàng
    
    # Scheduling
    scheduled_date = Column(DateTime)
    scheduled_time = Column(String(20))
    
    # Examination
    exam_date = Column(DateTime)
    performed_by = Column(String(255))  # Kỹ thuật viên thực hiện
    
    # Contrast (if used)
    contrast_used = Column(Boolean, default=False)
    contrast_type = Column(String(100))
    contrast_volume = Column(String(50))
    
    # Images
    image_urls = Column(JSON)  # List of image URLs
    dicom_url = Column(String(500))  # DICOM file URL
    total_images = Column(Integer, default=0)
    
    # Report
    radiologist_name = Column(String(255))  # Bác sĩ đọc phim
    report_date = Column(DateTime)
    
    # Findings
    findings = Column(Text)  # Mô tả hình ảnh
    impression = Column(Text)  # Kết luận
    recommendations = Column(Text)  # Khuyến nghị
    
    # Classification
    is_normal = Column(Boolean)
    is_urgent = Column(Boolean, default=False)
    severity = Column(String(20))  # Normal, Mild, Moderate, Severe
    
    # Status
    status = Column(String(20), default='ordered', index=True)
    # ordered, scheduled, in_progress, completed, reported, cancelled
    
    # Quality
    image_quality = Column(String(20))  # Excellent, Good, Fair, Poor
    technical_notes = Column(Text)
    
    # Verification
    verified_by = Column(String(255))
    verified_at = Column(DateTime)
    
    # Report File
    report_url = Column(String(500))  # PDF report URL
    
    # Payment
    price = Column(Float)
    paid = Column(Boolean, default=False)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", foreign_keys=[patient_id])
    doctor = relationship("Doctor", foreign_keys=[doctor_id])
    imaging_type = relationship("ImagingType", back_populates="imaging_orders")
    
    def __repr__(self):
        return f"<MedicalImaging(number={self.imaging_number}, status={self.status})>"
    
    @property
    def is_completed(self):
        """Check if imaging is completed"""
        return self.status in ['completed', 'reported']
