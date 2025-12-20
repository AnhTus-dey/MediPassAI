"""
Diagnosis Model - AI Pre-Diagnosis & Risk Score
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Diagnosis(Base):
    """AI Pre-Diagnosis Record"""
    __tablename__ = "diagnoses"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), index=True)
    
    # Symptoms Collection
    chief_complaint = Column(Text, nullable=False)  # Main complaint
    symptoms = Column(JSON)  # List of symptoms as JSON
    symptom_duration = Column(String(100))  # How long symptoms present
    symptom_severity = Column(String(50))  # Mild/Moderate/Severe
    
    # Vital Signs
    temperature = Column(Float)  # Celsius
    blood_pressure_systolic = Column(Integer)  # mmHg
    blood_pressure_diastolic = Column(Integer)  # mmHg
    heart_rate = Column(Integer)  # bpm
    respiratory_rate = Column(Integer)  # breaths per minute
    oxygen_saturation = Column(Float)  # SpO2 %
    
    # AI Analysis Results
    risk_score = Column(Float, nullable=False, index=True)  # 0-100
    risk_category = Column(String(20), index=True)  # Emergency/High/Normal
    confidence_score = Column(Float)  # AI confidence 0-1
    
    # Suggested Department & ICD codes
    suggested_department = Column(String(100))
    suggested_department_code = Column(String(20))
    suggested_icd_codes = Column(JSON)  # ICD-11 codes
    
    # AI Reasoning
    ai_reasoning = Column(Text)  # Why this risk score?
    differential_diagnosis = Column(JSON)  # List of possible conditions
    red_flags = Column(JSON)  # Warning signs detected
    
    # Chatbot Conversation
    conversation_log = Column(JSON)  # Full conversation history
    conversation_summary = Column(Text)
    
    # Doctor Override
    doctor_confirmed = Column(Boolean, default=False)
    doctor_diagnosis = Column(Text)  # Final diagnosis by doctor
    doctor_notes = Column(Text)
    
    # System Fields
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    processed_by_ai_version = Column(String(20))  # AI model version
    
    # Relationships
    patient = relationship("Patient", back_populates="diagnoses")
    appointment = relationship("Appointment", back_populates="diagnosis")
    
    def __repr__(self):
        return f"<Diagnosis(patient_id={self.patient_id}, risk={self.risk_score})>"
    
    @property
    def is_emergency(self):
        """Check if emergency level"""
        return self.risk_score >= 80
    
    @property
    def is_high_priority(self):
        """Check if high priority"""
        return 60 <= self.risk_score < 80
    
    @property
    def priority_level(self):
        """Get priority level"""
        if self.risk_score >= 80:
            return "EMERGENCY"
        elif self.risk_score >= 60:
            return "HIGH"
        else:
            return "NORMAL"
    
    @property
    def has_red_flags(self):
        """Check if has warning signs"""
        return self.red_flags and len(self.red_flags) > 0
    
    @property
    def blood_pressure(self):
        """Get blood pressure as string"""
        if self.blood_pressure_systolic and self.blood_pressure_diastolic:
            return f"{self.blood_pressure_systolic}/{self.blood_pressure_diastolic}"
        return None
