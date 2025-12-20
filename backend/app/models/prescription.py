"""
Prescription & Medicine Models - Quản lý đơn thuốc
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Medicine(Base):
    """Medicine/Drug Information"""
    __tablename__ = "medicines"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    medicine_code = Column(String(50), unique=True, index=True, nullable=False)
    medicine_name = Column(String(255), nullable=False, index=True)
    generic_name = Column(String(255))  # Tên hoạt chất
    brand_name = Column(String(255))    # Tên thương mại
    
    # Classification
    category = Column(String(100))  # Nhóm thuốc: Kháng sinh, Giảm đau...
    type = Column(String(50))       # Dạng: Viên nén, viên nang, xi-rô...
    
    # Dosage
    strength = Column(String(50))   # Hàm lượng: 500mg, 10ml...
    unit = Column(String(20))       # Đơn vị: mg, ml, viên...
    
    # Usage
    route = Column(String(50))      # Đường dùng: Uống, tiêm, bôi...
    indications = Column(Text)      # Chỉ định
    contraindications = Column(Text) # Chống chỉ định
    side_effects = Column(Text)     # Tác dụng phụ
    
    # Storage
    storage_condition = Column(String(255))  # Bảo quản
    shelf_life = Column(String(50))          # Hạn sử dụng
    
    # Pricing
    unit_price = Column(Float)      # Giá/đơn vị
    insurance_covered = Column(Boolean, default=True)  # BHYT chi trả
    
    # Stock
    current_stock = Column(Integer, default=0)
    min_stock = Column(Integer, default=10)
    
    # Status
    is_active = Column(Boolean, default=True)
    requires_prescription = Column(Boolean, default=True)  # Cần đơn thuốc
    
    # Manufacturer
    manufacturer = Column(String(255))
    country = Column(String(100))
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    prescription_items = relationship("PrescriptionItem", back_populates="medicine")
    
    def __repr__(self):
        return f"<Medicine(code={self.medicine_code}, name={self.medicine_name})>"


class Prescription(Base):
    """Medical Prescription - Đơn thuốc"""
    __tablename__ = "prescriptions"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Prescription Number
    prescription_number = Column(String(50), unique=True, index=True, nullable=False)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), index=True)
    diagnosis_id = Column(Integer, ForeignKey("diagnoses.id"), index=True)
    
    # Diagnosis
    diagnosis_text = Column(Text, nullable=False)  # Chẩn đoán
    icd_code = Column(String(20))  # Mã ICD-10
    
    # Prescription Details
    prescription_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    valid_until = Column(DateTime)  # Có hiệu lực đến
    
    # Instructions
    general_instructions = Column(Text)  # Lời dặn chung
    follow_up_date = Column(DateTime)    # Ngày tái khám
    
    # Status
    status = Column(String(20), default='pending', index=True)  # pending, dispensed, cancelled
    dispensed_at = Column(DateTime)
    dispensed_by = Column(String(255))  # Người phát thuốc
    
    # Payment
    total_amount = Column(Float, default=0.0)
    insurance_coverage = Column(Float, default=0.0)  # BHYT chi trả
    patient_payment = Column(Float, default=0.0)     # Bệnh nhân trả
    
    # Digital Signature
    doctor_signature = Column(Text)  # Base64 encoded signature
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", foreign_keys=[patient_id])
    doctor = relationship("Doctor", back_populates="prescriptions")
    appointment = relationship("Appointment", foreign_keys=[appointment_id])
    items = relationship("PrescriptionItem", back_populates="prescription", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Prescription(number={self.prescription_number}, patient_id={self.patient_id})>"


class PrescriptionItem(Base):
    """Prescription Item - Chi tiết đơn thuốc"""
    __tablename__ = "prescription_items"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    prescription_id = Column(Integer, ForeignKey("prescriptions.id"), nullable=False, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False, index=True)
    
    # Dosage Instructions
    quantity = Column(Integer, nullable=False)  # Số lượng
    dosage = Column(String(100), nullable=False)  # Liều lượng: "1 viên x 3 lần/ngày"
    frequency = Column(String(100))  # Tần suất: "Sáng-Trưa-Tối"
    duration = Column(String(50))    # Thời gian: "7 ngày", "2 tuần"
    
    # Administration
    route = Column(String(50))  # Đường dùng
    timing = Column(String(100))  # Thời điểm: "Trước/sau ăn", "Khi đói"
    special_instructions = Column(Text)  # Hướng dẫn đặc biệt
    
    # Pricing
    unit_price = Column(Float)
    total_price = Column(Float)
    
    # Status
    is_dispensed = Column(Boolean, default=False)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    prescription = relationship("Prescription", back_populates="items")
    medicine = relationship("Medicine", back_populates="prescription_items")
    
    def __repr__(self):
        return f"<PrescriptionItem(medicine_id={self.medicine_id}, qty={self.quantity})>"
