"""
Lab Test Models - Quản lý xét nghiệm
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class LabTestType(Base):
    """Lab Test Type/Category"""
    __tablename__ = "lab_test_types"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    test_code = Column(String(50), unique=True, index=True, nullable=False)
    test_name = Column(String(255), nullable=False)
    test_name_en = Column(String(255))
    
    # Category
    category = Column(String(100))  # Huyết học, Sinh hóa, Vi sinh...
    subcategory = Column(String(100))
    
    # Details
    description = Column(Text)
    purpose = Column(Text)  # Mục đích xét nghiệm
    
    # Sample
    sample_type = Column(String(100))  # Máu, nước tiểu, phân...
    sample_volume = Column(String(50))  # Thể tích mẫu cần
    
    # Preparation
    preparation_instructions = Column(Text)  # Chuẩn bị trước XN (nhịn ăn...)
    
    # Normal Range
    normal_range_min = Column(Float)
    normal_range_max = Column(Float)
    unit = Column(String(50))  # Đơn vị đo
    
    # Processing
    processing_time = Column(String(50))  # Thời gian có kết quả
    
    # Pricing
    price = Column(Float)
    insurance_covered = Column(Boolean, default=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    lab_tests = relationship("LabTest", back_populates="test_type")
    
    def __repr__(self):
        return f"<LabTestType(code={self.test_code}, name={self.test_name})>"


class LabTest(Base):
    """Lab Test Order & Result"""
    __tablename__ = "lab_tests"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Test Number
    test_number = Column(String(50), unique=True, index=True, nullable=False)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), index=True)
    test_type_id = Column(Integer, ForeignKey("lab_test_types.id"), nullable=False, index=True)
    
    # Order Details
    order_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    ordered_by = Column(String(255))  # Bác sĩ chỉ định
    clinical_info = Column(Text)  # Thông tin lâm sàng
    
    # Sample Collection
    sample_collected = Column(Boolean, default=False)
    sample_collection_date = Column(DateTime)
    sample_id = Column(String(50))  # Mã mẫu
    collected_by = Column(String(255))
    
    # Testing
    test_started_at = Column(DateTime)
    test_completed_at = Column(DateTime)
    tested_by = Column(String(255))  # Người thực hiện XN
    
    # Results
    result_value = Column(String(255))  # Kết quả
    result_unit = Column(String(50))
    result_interpretation = Column(String(50))  # Normal, High, Low, Critical
    result_note = Column(Text)  # Ghi chú kết quả
    
    # Result Details (for complex tests)
    detailed_results = Column(JSON)  # JSON cho XN nhiều chỉ số
    
    # Status
    status = Column(String(20), default='ordered', index=True)  
    # ordered, collected, processing, completed, cancelled
    
    # Quality Control
    is_valid = Column(Boolean, default=True)
    is_critical = Column(Boolean, default=False)  # Kết quả nguy kịch
    
    # Verification
    verified_by = Column(String(255))  # Người duyệt kết quả
    verified_at = Column(DateTime)
    
    # Reporting
    report_url = Column(String(500))  # Link to PDF report
    report_generated_at = Column(DateTime)
    
    # Payment
    price = Column(Float)
    paid = Column(Boolean, default=False)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", foreign_keys=[patient_id])
    doctor = relationship("Doctor", foreign_keys=[doctor_id])
    test_type = relationship("LabTestType", back_populates="lab_tests")
    
    def __repr__(self):
        return f"<LabTest(number={self.test_number}, status={self.status})>"
    
    @property
    def is_abnormal(self):
        """Check if result is abnormal"""
        return self.result_interpretation in ['High', 'Low', 'Critical']
