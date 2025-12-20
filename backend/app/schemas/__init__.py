"""
Schemas package initialization
"""
from app.schemas.patient import (
    PatientCreate,
    PatientUpdate,
    PatientResponse,
    PatientSearch,
    eKYCRequest,
    eKYCResponse
)
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentResponse,
    AppointmentWithPatient,
    QueueStatus
)
from app.schemas.diagnosis import (
    SymptomInput,
    DiagnosisCreate,
    DiagnosisResponse,
    RiskScoreResult,
    ChatbotRequest,
    ChatbotResponse,
    PreDiagnosisReport
)

__all__ = [
    "PatientCreate",
    "PatientUpdate",
    "PatientResponse",
    "PatientSearch",
    "eKYCRequest",
    "eKYCResponse",
    "AppointmentCreate",
    "AppointmentUpdate",
    "AppointmentResponse",
    "AppointmentWithPatient",
    "QueueStatus",
    "SymptomInput",
    "DiagnosisCreate",
    "DiagnosisResponse",
    "RiskScoreResult",
    "ChatbotRequest",
    "ChatbotResponse",
    "PreDiagnosisReport"
]
