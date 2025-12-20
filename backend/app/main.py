"""
MediPass AI - FastAPI Backend (COMPLETE WITH ALL FIELDS)
✅ Fix: Hoàn thiện tất cả eKYC endpoints
✅ Fix: Thêm đầy đủ OCR endpoints
✅ Fix: Thêm tất cả vital signs fields
✅ Fix: Cải thiện risk calculation
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uvicorn
import base64
# Import storage
from app.storage import storage
# Import VNPT Services
# Import VNPT Services
VNPT_SERVICES_AVAILABLE = False
try:
    from app.services.vnpt_ekyc_service import vnpt_ekyc_service
    from app.services.vnpt_smartbot_service import vnpt_smartbot_service
    from app.services.vnpt_smartvision_service import vnpt_smartvision_service
    from app.services.vnpt_smartreader_service import vnpt_smartreader_service
    from app.services.notification_service import notification_service
    VNPT_SERVICES_AVAILABLE = True
    print("✅ VNPT Services imported successfully!")
except ImportError as e:
    print(f"❌ VNPT Services import FAILED: {str(e)}")
    print("   → Kiểm tra: File tồn tại chưa? Path đúng chưa? Syntax lỗi?")


    
YOLO_AVAILABLE = False
try:
    from app.services.yolov8_vision_service import yolov8_vision_service
    YOLO_AVAILABLE = True
    print("✅ YOLOv8 imported successfully!")
except ImportError as e:
    print(f"❌ YOLOv8 import FAILED: {str(e)}")
    print("   → Kiểm tra: pip install ultralytics torch torchvision")
    
# ============================================
# APP SETUP
# ============================================
app = FastAPI(
    title="MediPass AI API",
    description="Backend for MediPass AI - Complete Medical Platform with VNPT Integration",
    version="10.1.0"
)
# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ============================================
# PYDANTIC MODELS
# ============================================
class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    role: str
    full_name: str = ""
class LoginRequest(BaseModel):
    username: str = ""
    email: str = ""
    password: str
class PatientCreateRequest(BaseModel):
    full_name: str
    email: str
    phone_number: str
    date_of_birth: str = ""
    gender: str = "male"
    address: str = ""
class DoctorCreateRequest(BaseModel):
    full_name: str
    email: str
    phone_number: str
    specialization: str = "General Medicine"
    years_of_experience: int = 0
class AppointmentCreateRequest(BaseModel):
    patient_id: str
    doctor_id: str = ""
    department: str
    appointment_date: str
    appointment_time: str
    reason: str = ""
    priority: str = "normal"
class DiagnosisCreateRequest(BaseModel):
    patient_id: str
    symptoms: str
    chief_complaint: str
    symptom_duration: str = ""
    symptom_severity: str = "Mild"
    temperature: float = 37.0
    blood_pressure_systolic: int = 120
    blood_pressure_diastolic: int = 80
    heart_rate: int = 80
    oxygen_saturation: float = 98.0
    respiratory_rate: int = 16
    weight: Optional[float] = None
    height: Optional[float] = None
class LabTestCreateRequest(BaseModel):
    patient_id: str
    test_name: str
    test_type: str = "Blood Test"
    clinical_info: str = ""
class PrescriptionCreateRequest(BaseModel):
    patient_id: str
    doctor_id: str
    diagnosis_text: str
    medications: List[Dict] = []
class NotificationCreateRequest(BaseModel):
    patient_id: str = ""
    doctor_id: str = ""
    title: str
    message: str
    type: str = "general"
    priority: str = "normal"
# ============================================
# INITIALIZE DEMO DATA
# ============================================
def init_demo_data():
    """Initialize demo data if storage is empty"""
 
    # Patients
    if len(storage.get_patients()) == 0:
        demo_patients = [
            {
                "id": "P0001",
                "full_name": "Nguyen Van A",
                "email": "nguyenvana@example.com",
                "phone_number": "+84901234567",
                "date_of_birth": "1990-01-15",
                "gender": "male",
                "address": "123 Main St, District 1, HCMC",
                "status": "active"
            },
            {
                "id": "P0002",
                "full_name": "Tran Thi B",
                "email": "tranthib@example.com",
                "phone_number": "+84901234568",
                "date_of_birth": "1985-05-20",
                "gender": "female",
                "address": "456 Second St, District 3, HCMC",
                "status": "active"
            }
        ]
        for p in demo_patients:
            storage.add_patient(p)
        print("✅ Demo patients created")
 
    # Doctors
    if len(storage.get_doctors()) == 0:
        demo_doctors = [
            {
                "full_name": "Dr. John Smith",
                "email": "john.smith@hospital.com",
                "phone_number": "+84901111111",
                "specialization": "Cardiology",
                "years_of_experience": 10,
                "rating": 4.8,
                "is_available": True
            },
            {
                "full_name": "Dr. Sarah Johnson",
                "email": "sarah.j@hospital.com",
                "phone_number": "+84902222222",
                "specialization": "Internal Medicine",
                "years_of_experience": 8,
                "rating": 4.9,
                "is_available": True
            }
        ]
        for d in demo_doctors:
            storage.add_doctor(d)
        print("✅ Demo doctors created")
 
    # Departments
    if len(storage.get_departments()) == 0:
        demo_depts = [
            {"department_code": "INT", "department_name": "Internal Medicine", "is_active": True},
            {"department_code": "CAR", "department_name": "Cardiology", "is_active": True},
            {"department_code": "PED", "department_name": "Pediatrics", "is_active": True},
            {"department_code": "ORT", "department_name": "Orthopedics", "is_active": True}
        ]
        for d in demo_depts:
            storage.add_department(d)
        print("✅ Demo departments created")
@app.on_event("startup")
async def startup_event():
    print("🚀 Starting MediPass AI Backend v10.1...")
    init_demo_data()
    print("✅ Server ready!")
# ============================================
# HEALTH CHECK
# ============================================
@app.get("/")
async def root():
    return {
        "app": "MediPass AI",
        "version": "10.1.0",
        "status": "running",
        "vnpt_services": VNPT_SERVICES_AVAILABLE,
        "timestamp": datetime.now().isoformat()
    }
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "vnpt_services": VNPT_SERVICES_AVAILABLE,
        "timestamp": datetime.now().isoformat(),
        "storage": {
            "patients": len(storage.get_patients()),
            "doctors": len(storage.get_doctors()),
            "appointments": len(storage.get_appointments()),
            "diagnoses": len(storage.get_diagnoses()),
            "lab_tests": len(storage.get_lab_tests()),
            "prescriptions": len(storage.get_prescriptions())
        }
    }
# ============================================
# AUTH APIs
# ============================================
@app.post("/api/auth/register")
async def register(request: RegisterRequest):
    """Register new user"""
    all_users = storage.get_patients()
    existing_user = next((u for u in all_users if
                         u.get('email') == request.email or
                         u.get('username') == request.username), None)
 
    if existing_user:
        raise HTTPException(status_code=400, detail="Email or username already exists")
 
    user_data = {
        "username": request.username,
        "email": request.email,
        "password": request.password,
        "full_name": request.full_name or request.username,
        "role": request.role,
        "status": "active",
        "phone_number": "",
        "date_of_birth": "",
        "gender": "male",
        "address": "",
        "is_verified": False
    }
    user = storage.add_patient(user_data)
 
    user_response = {k: v for k, v in user.items() if k != 'password'}
 
    return {
        "success": True,
        "user": user_response,
        "token": "demo_token_123"
    }
@app.post("/api/auth/login")
async def login(request: LoginRequest):
    """User login"""
    if not request.username and not request.email:
        raise HTTPException(status_code=400, detail="Username or email is required")
    if not request.password:
        raise HTTPException(status_code=400, detail="Password is required")
 
    all_users = storage.get_patients()
    user = next((u for u in all_users if u.get('email') == request.email or u.get('username') == request.username), None)
 
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username/email or password")
 
    if user.get('password') != request.password:
        raise HTTPException(status_code=401, detail="Invalid username/email or password")
 
    user_response = {
        "id": user.get('id'),
        "username": user.get('username', ''),
        "email": user.get('email', ''),
        "full_name": user.get('full_name', 'Demo User'),
        "role": user.get('role', 'patient')
    }
 
    return {
        "success": True,
        "access_token": "demo_token_123",
        "token": "demo_token_123",
        "user": user_response
    }
# ============================================
# PATIENTS APIs
# ============================================
@app.post("/api/patients")
async def create_patient(request: PatientCreateRequest):
    patient_data = {
        "full_name": request.full_name,
        "email": request.email,
        "phone_number": request.phone_number,
        "date_of_birth": request.date_of_birth,
        "gender": request.gender,
        "address": request.address,
        "status": "active"
    }
    patient = storage.add_patient(patient_data)
    return {"success": True, "patient": patient}
@app.get("/api/patients")
async def get_patients(skip: int = 0, limit: int = 20):
    patients = storage.get_patients()
    return {"patients": patients[skip:skip+limit], "total": len(patients)}
@app.get("/api/patients/{patient_id}")
async def get_patient(patient_id: str):
    patient = storage.get_patient(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient
@app.put("/api/patients/{patient_id}")
async def update_patient(patient_id: str, updates: dict):
    patient = storage.update_patient(patient_id, updates)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return {"success": True, "patient": patient}
# ============================================
# DOCTORS APIs
# ============================================
# ============================================
# SYMPTOM CHECKER APIs (NEW)
# ============================================

@app.post("/api/symptom-checker/analyze")
async def analyze_symptoms(request: dict):
    """
    ✅ NEW: Phân tích triệu chứng và gợi ý chuyên khoa
    """
    try:
        patient_id = request.get("patient_id")
        symptoms = request.get("symptoms", [])
        additional_info = request.get("additional_info", "")
        
        # ✅ Nếu có VNPT SmartBot, dùng AI
        if VNPT_SERVICES_AVAILABLE:
            try:
                # Tạo prompt cho chatbot
                symptoms_text = ", ".join(symptoms)
                prompt = f"Bệnh nhân có các triệu chứng: {symptoms_text}. {additional_info}. Hãy gợi ý chuyên khoa phù hợp."
                
                bot_result = await vnpt_smartbot_service.send_message(
                    text=prompt,
                    sender_id=patient_id or "guest"
                )
                
                if bot_result.get("success"):
                    responses = bot_result["data"]["responses"]
                    ai_suggestion = responses[0]["text"] if responses else ""
                else:
                    ai_suggestion = ""
            except:
                ai_suggestion = ""
        else:
            ai_suggestion = ""
        
        # ✅ Rule-based fallback
        suggested_specialty = determine_specialty_from_symptoms(symptoms)
        priority = determine_priority_from_symptoms(symptoms)
        confidence = calculate_confidence(symptoms)
        
        # ✅ Lưu vào storage
        analysis_data = {
            "patient_id": patient_id,
            "symptoms": symptoms,
            "additional_info": additional_info,
            "suggested_specialty": suggested_specialty,
            "priority": priority,
            "confidence": confidence,
            "ai_suggestion": ai_suggestion,
            "created_at": datetime.now().isoformat(),
            "status": "pending_appointment"
        }
        
        analysis = storage.add_symptom_analysis(analysis_data)
        
        return {
            "success": True,
            "analysis": analysis,
            "suggested_specialty": suggested_specialty,
            "priority": priority,
            "confidence": confidence,
            "ai_suggestion": ai_suggestion
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/symptom-checker/history/{patient_id}")
async def get_symptom_history(patient_id: str):
    """
    ✅ NEW: Lấy lịch sử phân tích triệu chứng
    """
    try:
        analyses = storage.get_symptom_analyses(patient_id)
        return {
            "success": True,
            "analyses": analyses,
            "total": len(analyses)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# HELPER FUNCTIONS FOR SYMPTOM ANALYSIS
# ============================================

def determine_specialty_from_symptoms(symptoms: List[str]) -> str:
    """Determine medical specialty from symptoms"""
    symptoms_lower = [s.lower() for s in symptoms]
    
    # Heart/Chest
    if any(kw in " ".join(symptoms_lower) for kw in ["chest pain", "heart", "palpitations", "shortness of breath"]):
        return "Cardiology"
    
    # Respiratory
    if any(kw in " ".join(symptoms_lower) for kw in ["cough", "breathing", "lung", "wheezing"]):
        return "Pulmonology"
    
    # Digestive
    if any(kw in " ".join(symptoms_lower) for kw in ["stomach", "abdominal", "nausea", "vomiting", "diarrhea"]):
        return "Gastroenterology"
    
    # Neurological
    if any(kw in " ".join(symptoms_lower) for kw in ["headache", "dizziness", "seizure", "numbness"]):
        return "Neurology"
    
    # Musculoskeletal
    if any(kw in " ".join(symptoms_lower) for kw in ["joint pain", "back pain", "muscle", "bone"]):
        return "Orthopedics"
    
    # Skin
    if any(kw in " ".join(symptoms_lower) for kw in ["rash", "skin", "itching", "lesion"]):
        return "Dermatology"
    
    # Default
    return "Internal Medicine"


def determine_priority_from_symptoms(symptoms: List[str]) -> str:
    """Determine priority level from symptoms"""
    symptoms_lower = [s.lower() for s in symptoms]
    symptoms_text = " ".join(symptoms_lower)
    
    # Emergency
    emergency_keywords = ["chest pain", "difficulty breathing", "severe bleeding", "unconscious", "stroke", "heart attack"]
    if any(kw in symptoms_text for kw in emergency_keywords):
        return "emergency"
    
    # High
    high_keywords = ["high fever", "severe pain", "persistent vomiting", "confusion"]
    if any(kw in symptoms_text for kw in high_keywords):
        return "high"
    
    # Normal
    return "normal"


def calculate_confidence(symptoms: List[str]) -> float:
    """Calculate confidence score based on symptom specificity"""
    if len(symptoms) >= 3:
        return 0.85
    elif len(symptoms) == 2:
        return 0.70
    else:
        return 0.55
    
@app.post("/api/doctors")
async def create_doctor(request: DoctorCreateRequest):
    doctor_data = {
        "full_name": request.full_name,
        "email": request.email,
        "phone_number": request.phone_number,
        "specialization": request.specialization,
        "years_of_experience": request.years_of_experience,
        "is_available": True,
        "rating": 4.5
    }
    doctor = storage.add_doctor(doctor_data)
    return {"success": True, "doctor": doctor}
# ============================================
# DOCTOR PROFILE API
# ============================================
@app.get("/api/doctors/profile/{user_id}")
async def get_doctor_profile(user_id: str):
    """Get doctor profile by user_id"""
    doctors = storage.get_doctors()
    
    # Tìm doctor theo id hoặc email
    doctor = None
    patient = storage.get_patient(user_id)
    
    if patient and patient.get('role') == 'doctor':
        # Nếu user là doctor, tìm trong bảng doctors bằng email
        doctor = next((d for d in doctors if d.get('email') == patient.get('email')), None)
    
    if not doctor:
        # Thử tìm trực tiếp bằng user_id
        doctor = next((d for d in doctors if d.get('id') == user_id or d.get('doctor_id') == user_id), None)
    
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")
    
    return {
        "success": True,
        "doctor": doctor
    }
@app.get("/api/doctors")
async def get_doctors(skip: int = 0, limit: int = 20):
    doctors = storage.get_doctors()
    return {"doctors": doctors[skip:skip+limit], "total": len(doctors)}
@app.get("/api/doctors/{doctor_id}")
async def get_doctor(doctor_id: str):
    doctor = storage.get_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor
# ============================================
# ✅ COMPLETE eKYC APIs
# ============================================
# Trong main.py, tìm endpoint /api/ekyc/verify-complete và thêm logging:

@app.post("/api/ekyc/verify-complete")
async def verify_ekyc_complete(
    front_image: UploadFile = File(...),
    back_image: UploadFile = File(...),
    face_image: UploadFile = File(...),
    face_near: UploadFile = File(None),
    face_far: UploadFile = File(None),
    card_type: int = Form(None)  # ✅ ĐỔI: None = auto-detect
):
    """✅ COMPLETE: eKYC verification với 6 bước đầy đủ"""
    
    # ✅ THÊM: Log để debug
    print(f"\n🔍 eKYC Request received")
    print(f"   - card_type from request: {card_type}")
    print(f"   - VNPT_SERVICES_AVAILABLE: {VNPT_SERVICES_AVAILABLE}")
    
    if not VNPT_SERVICES_AVAILABLE:
        print("⚠️  Running in DEMO mode")
        return {
            "success": True,
            "message": "eKYC verified (Demo mode)",
            "match_result": "MATCH",
            "match_score": 95.5,
            "data": {
                "full_name": "Nguyen Van A",
                "id_number": "001234567890",
                "date_of_birth": "01/01/1990",
                "gender": "male",
                "place_of_residence": "123 Main St"
            },
            "checks": {
                "card_front_liveness": True,
                "card_back_liveness": True,
                "has_mask": False,
                "face_match": True
            }
        }
 
    try:
        # Read images
        front_bytes = await front_image.read()
        back_bytes = await back_image.read()
        face_bytes = await face_image.read()
        
        print(f"📥 Images read: front={len(front_bytes)} back={len(back_bytes)} face={len(face_bytes)} bytes")
     
        # Read optional images
        face_near_bytes = await face_near.read() if face_near else None
        face_far_bytes = await face_far.read() if face_far else None
     
        # ✅ FIX: Validate card_type
        if card_type is not None and card_type not in [-1, 0, 2, 4, 5, 6, 7, 9]:
            print(f"⚠️  Invalid card_type {card_type}, using auto-detect")
            card_type = None
     
        # Call complete eKYC flow
        print(f"🚀 Calling vnpt_ekyc_service.complete_ekyc_flow with card_type={card_type}...")
        result = await vnpt_ekyc_service.complete_ekyc_flow(
            front_image=front_bytes,
            back_image=back_bytes,
            face_image=face_bytes,
            face_near=face_near_bytes,
            face_far=face_far_bytes,
            card_type=card_type  # ✅ Giờ sẽ là None hoặc giá trị hợp lệ
        )
        
        print(f"📤 VNPT result: success={result.get('success')}, match={result.get('match_result')}")
        
        # ✅ THÊM: Kiểm tra result trước khi xử lý
        if not result.get("success"):
            print(f"❌ eKYC failed: {result.get('error')}")
            raise HTTPException(
                status_code=400,
                detail=result.get('error', 'eKYC verification failed')
            )
        
        # Save patient if successful
        if result.get("match_result") == "MATCH":
            patient_data = {
                "full_name": result["data"].get("full_name", ""),
                "id_number": result["data"].get("id_number", ""),
                "date_of_birth": result["data"].get("date_of_birth", ""),
                "gender": result["data"].get("gender", ""),
                "address": result["data"].get("place_of_residence", ""),
                "ekyc_verified": True,
                "ekyc_score": result.get("match_score", 0),
                "ekyc_checks": result.get("checks", {})
            }
            patient = storage.add_patient(patient_data)
            result["patient_id"] = patient["id"]
            print(f"✅ Patient created: {patient['id']}")
        else:
            print(f"⚠️  Face match failed: {result.get('match_result')}")
     
        return result
     
    except HTTPException:
        raise
    except Exception as e:
        print(f"💥 eKYC error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"eKYC error: {str(e)}")
    
@app.post("/api/ekyc/ocr-only")
async def ekyc_ocr_only(
    front_image: UploadFile = File(...),
    back_image: UploadFile = File(...),
    card_type: int = Form(None)  # ✅ ĐỔI: None = auto-detect
):
    """
    ✅ NEW: OCR only (không cần face matching)
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {
            "success": True,
            "data": {
                "full_name": "Nguyen Van A",
                "id_number": "001234567890"
            }
        }
 
    try:
        front_bytes = await front_image.read()
        back_bytes = await back_image.read()
        
        # ✅ FIX: Validate card_type
        if card_type is not None and card_type not in [-1, 0, 2, 4, 5, 6, 7, 9]:
            print(f"⚠️  Invalid card_type {card_type}, using auto-detect")
            card_type = None
     
        # Upload
        front_upload = await vnpt_ekyc_service.upload_file(front_bytes, "ID Front")
        back_upload = await vnpt_ekyc_service.upload_file(back_bytes, "ID Back")
     
        if not front_upload.get("success") or not back_upload.get("success"):
            raise HTTPException(status_code=500, detail="Upload failed")
     
        # OCR
        ocr_result = await vnpt_ekyc_service.ocr_id_card(
            front_upload["hash"],
            back_upload["hash"],
            card_type  # ✅ Giờ sẽ là None hoặc giá trị hợp lệ
        )
     
        return ocr_result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/ekyc/check-liveness")
async def check_card_liveness(
    card_image: UploadFile = File(...)
):
    """
    ✅ NEW: Kiểm tra liveness của giấy tờ
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {
            "success": True,
            "data": {"is_live": True, "liveness": "success"}
        }
 
    try:
        card_bytes = await card_image.read()
     
        # Upload
        upload_result = await vnpt_ekyc_service.upload_file(card_bytes, "Card Check")
        if not upload_result.get("success"):
            raise HTTPException(status_code=500, detail="Upload failed")
     
        # Check liveness
        liveness_result = await vnpt_ekyc_service.check_card_liveness(upload_result["hash"])
     
        return liveness_result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
# ============================================
# ✅ COMPLETE COMPUTER VISION APIs
# ============================================
@app.post("/api/vision/waiting-room")
async def analyze_waiting_room(self, image_data: bytes) -> Dict[str, Any]:
    """Analyze waiting room occupancy"""
    try:
        people_result = await self.detect_people(image_data, draw_boxes=True)
        
        if not people_result.get("success"):
            return people_result
        
        people_count = people_result["data"]["people_count"]
        
        # Determine status
        if people_count == 0:
            status = "empty"
            message = "Phòng chờ trống"
        elif people_count <= 5:
            status = "low"
            message = "Phòng chờ ít người"
        elif people_count <= 15:
            status = "moderate"
            message = "Phòng chờ đông vừa"
        else:
            status = "crowded"
            message = "Phòng chờ đông người"
        
        return {
            "success": True,
            "data": {
                "people_count": people_count,
                "status": status,
                "message": message,
                "detections": people_result["data"]["detections"],  # ✅ Include raw detections
                "confidence_scores": people_result["data"]["confidence_scores"],
                "annotated_image": people_result["data"].get("annotated_image")  # ✅ Keep annotated image as fallback
            }
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}
    
@app.post("/api/vision/parking")
async def parking_lot_monitoring(self, image_data: bytes) -> Dict[str, Any]:
    """Monitor parking lot"""
    try:
        vehicle_result = await self.detect_vehicles(image_data, draw_boxes=True)
        
        if not vehicle_result.get("success"):
            return vehicle_result
        
        vehicle_count = vehicle_result["data"]["total_vehicles"]
        vehicle_types = vehicle_result["data"]["vehicle_types"]
        
        return {
            "success": True,
            "data": {
                "total_vehicles": vehicle_count,
                "vehicle_types": vehicle_types,
                "detections": vehicle_result["data"]["detections"],  # ✅ Include raw detections
                "confidence_scores": vehicle_result["data"]["confidence_scores"],
                "message": f"Phát hiện {vehicle_count} phương tiện",
                "annotated_image": vehicle_result["data"].get("annotated_image")  # ✅ Keep annotated image
            }
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}
    
@app.post("/api/vision/verify-identity")
async def verify_patient_identity(image: UploadFile = File(...)):
    """
    ✅ NEW: Xác minh danh tính bệnh nhân
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {
            "success": True,
            "data": {"face_detected": True}
        }
 
    try:
        image_data = await image.read()
        result = await vnpt_smartvision_service.verify_patient_identity(image_data)
     
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/vision/count-queue")
async def count_queue(
    image: UploadFile = File(...),
    location: str = Form("Registration")
):
    """
    ✅ NEW: Đếm người xếp hàng
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {
            "success": True,
            "data": {"queue_count": 3}
        }
 
    try:
        image_data = await image.read()
        result = await vnpt_smartvision_service.count_people_in_queue(image_data, location)
     
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
# ============================================
# ✅ COMPLETE OCR APIs
# ============================================
@app.post("/api/ocr/insurance-card")
async def ocr_insurance_card(image: UploadFile = File(...)):
    """✅ FIXED: OCR Insurance Card (BHYT)"""
    if not VNPT_SERVICES_AVAILABLE:
        return {
            "success": True,
            "data": {
                "insurance_number": "DN1234567890123",
                "full_name": "NGUYEN VAN A",
                "valid_to": "2025-12-31"
            }
        }
 
    try:
        image_data = await image.read()
        result = await vnpt_smartreader_service.ocr_insurance_card(image_data)
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/ocr/birth-certificate")
async def ocr_birth_certificate(document: UploadFile = File(...)):
    """
    ✅ NEW: OCR Giấy khai sinh
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {"success": True, "data": {}}
 
    try:
        doc_data = await document.read()
     
        # Upload
        upload_result = await vnpt_smartreader_service.upload_file(doc_data, "Birth Certificate")
        if not upload_result.get("success"):
            raise HTTPException(status_code=500, detail="Upload failed")
     
        # OCR
        result = await vnpt_smartreader_service.ocr_giay_khai_sinh(
            upload_result["hash"],
            upload_result["file_type"]
        )
     
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/ocr/marriage-certificate")
async def ocr_marriage_certificate(document: UploadFile = File(...)):
    """
    ✅ NEW: OCR Giấy đăng ký kết hôn
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {"success": True, "data": {}}
 
    try:
        doc_data = await document.read()
     
        upload_result = await vnpt_smartreader_service.upload_file(doc_data, "Marriage Certificate")
        if not upload_result.get("success"):
            raise HTTPException(status_code=500, detail="Upload failed")
     
        result = await vnpt_smartreader_service.ocr_giay_dang_ky_ket_hon(
            upload_result["hash"],
            upload_result["file_type"]
        )
     
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/ocr/business-license")
async def ocr_business_license(document: UploadFile = File(...)):
    """
    ✅ NEW: OCR Giấy đăng ký kinh doanh
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {"success": True, "data": {}}
 
    try:
        doc_data = await document.read()
     
        upload_result = await vnpt_smartreader_service.upload_file(doc_data, "Business License")
        if not upload_result.get("success"):
            raise HTTPException(status_code=500, detail="Upload failed")
     
        result = await vnpt_smartreader_service.ocr_dang_ky_ho_kinh_doanh(
            upload_result["hash"],
            upload_result["file_type"]
        )
     
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/ocr/invoice")
async def ocr_invoice(document: UploadFile = File(...)):
    """
    ✅ NEW: OCR Hóa đơn GTGT
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {"success": True, "data": {}}
 
    try:
        doc_data = await document.read()
     
        upload_result = await vnpt_smartreader_service.upload_file(doc_data, "Invoice")
        if not upload_result.get("success"):
            raise HTTPException(status_code=500, detail="Upload failed")
     
        result = await vnpt_smartreader_service.ocr_hoa_don_gtgt(
            upload_result["hash"],
            upload_result["file_type"]
        )
     
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/ocr/administrative-document")
async def ocr_admin_document(document: UploadFile = File(...)):
    """
    ✅ NEW: OCR Văn bản hành chính
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {"success": True, "data": {}}
 
    try:
        doc_data = await document.read()
     
        upload_result = await vnpt_smartreader_service.upload_file(doc_data, "Admin Document")
        if not upload_result.get("success"):
            raise HTTPException(status_code=500, detail="Upload failed")
     
        result = await vnpt_smartreader_service.ocr_van_ban_hanh_chinh(
            upload_result["hash"],
            upload_result["file_type"]
        )
     
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/ocr/medical-document")
async def ocr_medical_document(
    document: UploadFile = File(...),
    doc_type: str = Form("prescription")
):
    """✅ FIXED: OCR Medical Documents"""
    if not VNPT_SERVICES_AVAILABLE:
        return {
            "success": True,
            "document_type": doc_type,
            "data": {"text": "Extracted medical document text..."}
        }
 
    try:
        doc_data = await document.read()
        result = await vnpt_smartreader_service.ocr_medical_document(doc_data, doc_type)
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/ocr/template")
async def ocr_with_template(
    document: UploadFile = File(...),
    template_id: str = Form(...)
):
    """
    ✅ NEW: OCR với template có sẵn
    """
    if not VNPT_SERVICES_AVAILABLE:
        return {"success": True, "data": {}}
 
    try:
        doc_data = await document.read()
     
        upload_result = await vnpt_smartreader_service.upload_file(doc_data, "Template OCR")
        if not upload_result.get("success"):
            raise HTTPException(status_code=500, detail="Upload failed")
     
        result = await vnpt_smartreader_service.ocr_template(
            upload_result["hash"],
            template_id,
            upload_result["file_type"]
        )
     
        return result
     
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
# ============================================
# CHATBOT APIs (Using VNPT SmartBot)
# ============================================
@app.post("/api/vnpt/smartbot/chat")
async def chat_smartbot(request: dict):
    """Chat with AI medical assistant"""
    if not VNPT_SERVICES_AVAILABLE:
        return {
            "success": True,
            "response": f"Based on your symptoms, I recommend visiting Internal Medicine.",
            "department": "Internal Medicine",
            "priority": "normal"
        }
 
    try:
        patient_id = request.get("patient_id", "guest")
        message = request.get("message", "")
        session_id = request.get("session_id")
     
        result = await vnpt_smartbot_service.send_message(
            text=message,
            sender_id=patient_id,
            session_id=session_id
        )
     
        if result.get("success"):
            responses = result["data"]["responses"]
            bot_reply = responses[0]["text"] if responses else "Xin lỗi, tôi không hiểu câu hỏi."
         
            return {
                "success": True,
                "response": bot_reply,
                "session_id": result["session_id"],
                "responses": responses
            }
        else:
            raise HTTPException(status_code=500, detail=result.get("error"))
         
    except Exception as e:
        return {
            "success": True,
            "response": "Hệ thống đang bận, vui lòng thử lại sau."
        }
# ============================================
# APPOINTMENTS APIs
# ============================================
@app.post("/api/appointments")
async def create_appointment(request: AppointmentCreateRequest):
    appointment_data = {
        "patient_id": request.patient_id,
        "doctor_id": request.doctor_id,
        "department": request.department,
        "appointment_date": request.appointment_date,
        "appointment_time": request.appointment_time,
        "reason": request.reason,
        "priority": request.priority,
        "status": "scheduled"
    }
    appointment = storage.add_appointment(appointment_data)
    # Integrate notification for patient
    patient = storage.get_patient(request.patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    doctor = storage.get_doctor(request.doctor_id) if request.doctor_id else None
    # Add notification to storage
    notification_data = {
        "patient_id": request.patient_id,
        "title": "New Appointment Scheduled",
        "message": f"Your appointment with {doctor['full_name'] if doctor else 'a doctor'} in {request.department} on {request.appointment_date} at {request.appointment_time} has been scheduled.",
        "type": "appointment_reminder",
        "priority": request.priority,
        "is_read": False,
        "created_at": datetime.now().isoformat()
    }
    storage.add_notification(notification_data)
    # Send via notification_service
    recipient = {
        "email": patient.get("email"),
        "phone": patient.get("phone_number")
    }
    channels = []
    if recipient["email"]:
        channels.append("email")
    if recipient["phone"]:
        channels.append("sms")
    if channels:
        data = {
            "patient_name": patient["full_name"],
            "doctor_name": doctor["full_name"] if doctor else "TBD",
            "appointment_date": request.appointment_date,
            "appointment_time": request.appointment_time
        }
        await notification_service.send_notification(
            channels=channels,
            recipient=recipient,
            notification_type="appointment_reminder",
            data=data
        )
    # Optionally notify doctor
    if doctor:
        doctor_notification = {
            "doctor_id": request.doctor_id,
            "title": "New Appointment",
            "message": f"You have a new appointment with patient {patient['full_name']} on {request.appointment_date} at {request.appointment_time}.",
            "type": "appointment_new",
            "priority": request.priority,
            "is_read": False,
            "created_at": datetime.now().isoformat()
        }
        storage.add_notification(doctor_notification)
        doctor_recipient = {
            "email": doctor.get("email"),
            "phone": doctor.get("phone_number")
        }
        doctor_channels = []
        if doctor_recipient["email"]:
            doctor_channels.append("email")
        if doctor_recipient["phone"]:
            doctor_channels.append("sms")
        if doctor_channels:
            doctor_data = {
                "title": "New Appointment",
                "body": f"You have a new appointment with patient {patient['full_name']} on {request.appointment_date} at {request.appointment_time}."
            }
            await notification_service.send_notification(
                channels=doctor_channels,
                recipient=doctor_recipient,
                notification_type="general",
                data=doctor_data
            )
    return {"success": True, "appointment": appointment}
# Add this endpoint to main.py after the existing /api/patients endpoint

@app.get("/api/patients/list/enhanced")
async def get_enhanced_patient_list(skip: int = 0, limit: int = 1000):
    """
    ✅ NEW: Enhanced patient list with statistics
    Returns patients with additional info like total visits, last visit, etc.
    """
    patients = storage.get_patients()[skip:skip+limit]
    all_appointments = storage.get_appointments()
    all_diagnoses = storage.get_diagnoses()
    
    # Enrich each patient with statistics
    enhanced_patients = []
    for patient in patients:
        patient_id = patient['id']
        
        # Count visits (appointments + diagnoses)
        patient_appointments = [a for a in all_appointments if a.get('patient_id') == patient_id]
        patient_diagnoses = [d for d in all_diagnoses if d.get('patient_id') == patient_id]
        
        total_visits = len(patient_appointments) + len(patient_diagnoses)
        
        # Get last visit date
        last_visit = None
        all_visits = []
        
        for apt in patient_appointments:
            if apt.get('created_at'):
                all_visits.append(apt['created_at'])
        
        for diag in patient_diagnoses:
            if diag.get('created_at'):
                all_visits.append(diag['created_at'])
        
        if all_visits:
            all_visits.sort(reverse=True)
            last_visit = all_visits[0]
        
        # Add enriched data
        enhanced_patient = {
            **patient,
            'total_visits': total_visits,
            'last_visit': last_visit,
            'total_appointments': len(patient_appointments),
            'total_diagnoses': len(patient_diagnoses)
        }
        
        enhanced_patients.append(enhanced_patient)
    
    return {
        "patients": enhanced_patients,
        "total": len(enhanced_patients)
    }
@app.get("/api/appointments")
async def get_appointments():
    appointments = storage.get_appointments()
    return {"appointments": appointments, "total": len(appointments)}
@app.get("/api/appointments/patient/{patient_id}")
async def get_patient_appointments(patient_id: str):
    all_appointments = storage.get_appointments()
    patient_appointments = [a for a in all_appointments if a.get('patient_id') == patient_id]
    return {"appointments": patient_appointments, "total": len(patient_appointments)}
@app.get("/api/appointments/doctor/{doctor_id}")
async def get_doctor_appointments(doctor_id: str):
    """Get all appointments for a specific doctor"""
    all_appointments = storage.get_appointments()
    
    # ✅ FIX: Tìm doctor để lấy tất cả các ID có thể
    doctor = storage.get_doctor(doctor_id)
    possible_ids = [doctor_id]
    
    if doctor:
        # Thêm tất cả các ID format khác nhau
        if doctor.get('id'):
            possible_ids.append(doctor['id'])
        if doctor.get('doctor_id'):
            possible_ids.append(doctor['doctor_id'])
    
    # Tìm appointments với bất kỳ ID nào
    doctor_appointments = [
        a for a in all_appointments 
        if a.get('doctor_id') in possible_ids
    ]
    
    print(f"🔍 Searching for doctor_id in: {possible_ids}")
    print(f"✅ Found {len(doctor_appointments)} appointments")
    
    # Enrich with patient info
    for apt in doctor_appointments:
        patient = storage.get_patient(apt.get('patient_id'))
        if patient:
            apt['patient'] = {
                'full_name': patient.get('full_name'),
                'phone_number': patient.get('phone_number'),
                'email': patient.get('email')
            }
    
    return {"appointments": doctor_appointments, "total": len(doctor_appointments)}

@app.put("/api/appointments/{appointment_id}")
async def update_appointment(appointment_id: str, updates: dict):
    appointment = storage.update_appointment(appointment_id, updates)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    # If status changed to cancelled or rescheduled, send notification
    if "status" in updates and updates["status"] in ["cancelled", "rescheduled"]:
        patient = storage.get_patient(appointment["patient_id"])
        if patient:
            notification_data = {
                "patient_id": appointment["patient_id"],
                "title": f"Appointment {updates['status'].capitalize()}",
                "message": f"Your appointment on {appointment['appointment_date']} at {appointment['appointment_time']} has been {updates['status']}.",
                "type": "appointment_update",
                "priority": appointment["priority"],
                "is_read": False,
                "created_at": datetime.now().isoformat()
            }
            storage.add_notification(notification_data)
            recipient = {
                "email": patient.get("email"),
                "phone": patient.get("phone_number")
            }
            channels = []
            if recipient["email"]:
                channels.append("email")
            if recipient["phone"]:
                channels.append("sms")
            if channels:
                data = {
                    "title": notification_data["title"],
                    "body": notification_data["message"]
                }
                await notification_service.send_notification(
                    channels=channels,
                    recipient=recipient,
                    notification_type="general",
                    data=data
                )
    return {"success": True, "appointment": appointment}
# ============================================
# ✅ COMPLETE DIAGNOSIS APIs WITH ALL VITAL SIGNS
# ============================================
@app.post("/api/diagnosis")
async def create_diagnosis(request: DiagnosisCreateRequest):
    """
    ✅ COMPLETE: Improved risk calculation with all vital signs
    """
    # Enhanced risk calculation
    risk_score = 50
    risk_factors = []
   
    # Temperature risk
    if request.temperature > 38.5:
        risk_score += 20
        risk_factors.append("High fever")
    elif request.temperature > 37.5:
        risk_score += 10
        risk_factors.append("Mild fever")
    elif request.temperature < 35.0:
        risk_score += 15
        risk_factors.append("Hypothermia")
   
    # Heart rate risk
    if request.heart_rate > 100:
        risk_score += 15
        risk_factors.append("Tachycardia")
    elif request.heart_rate > 90:
        risk_score += 8
        risk_factors.append("Elevated heart rate")
    elif request.heart_rate < 60:
        risk_score += 10
        risk_factors.append("Bradycardia")
   
    # Blood pressure risk
    if request.blood_pressure_systolic > 140:
        risk_score += 10
        risk_factors.append("High blood pressure")
    elif request.blood_pressure_systolic < 90:
        risk_score += 15
        risk_factors.append("Low blood pressure")
   
    if request.blood_pressure_diastolic > 90:
        risk_score += 8
        risk_factors.append("High diastolic pressure")
    elif request.blood_pressure_diastolic < 60:
        risk_score += 10
        risk_factors.append("Low diastolic pressure")
   
    # Oxygen saturation risk (CRITICAL)
    if request.oxygen_saturation < 90:
        risk_score += 30
        risk_factors.append("Critical low oxygen")
    elif request.oxygen_saturation < 95:
        risk_score += 20
        risk_factors.append("Low oxygen saturation")
    elif request.oxygen_saturation < 97:
        risk_score += 10
        risk_factors.append("Mild low oxygen")
   
    # Respiratory rate risk
    if request.respiratory_rate > 20:
        risk_score += 10
        risk_factors.append("Tachypnea")
    elif request.respiratory_rate < 12:
        risk_score += 10
        risk_factors.append("Bradypnea")
   
    # Severity adjustment
    if request.symptom_severity == "Severe":
        risk_score += 15
        risk_factors.append("Severe symptoms")
    elif request.symptom_severity == "Moderate":
        risk_score += 5
        risk_factors.append("Moderate symptoms")
   
    # Duration adjustment
    if request.symptom_duration == "Months":
        risk_score += 5
        risk_factors.append("Chronic condition")
    elif request.symptom_duration == "Weeks":
        risk_score += 3
   
    # Cap risk score
    risk_score = min(risk_score, 100)
   
    # Determine risk category
    risk_category = "LOW"
    if risk_score >= 80:
        risk_category = "HIGH"
    elif risk_score >= 60:
        risk_category = "MODERATE"
   
    # Calculate BMI if weight and height provided
    bmi = None
    bmi_category = None
    if request.weight and request.height:
        height_m = request.height / 100
        bmi = round(request.weight / (height_m ** 2), 1)
       
        if bmi < 18.5:
            bmi_category = "Underweight"
        elif bmi < 25:
            bmi_category = "Normal"
        elif bmi < 30:
            bmi_category = "Overweight"
        else:
            bmi_category = "Obese"
   
    # Suggest department based on symptoms and risk
    suggested_department = "Internal Medicine"
    if risk_score >= 80:
        suggested_department = "Emergency"
    elif "heart" in request.chief_complaint.lower() or "chest pain" in request.chief_complaint.lower():
        suggested_department = "Cardiology"
    elif "breathing" in request.chief_complaint.lower() or "cough" in request.chief_complaint.lower():
        suggested_department = "Pulmonology"
   
    # Generate recommended actions
    recommended_actions = []
    if risk_score >= 80:
        recommended_actions.append("⚠️ Seek immediate emergency care")
        recommended_actions.append("Do not drive yourself to hospital")
    elif risk_score >= 60:
        recommended_actions.append("Schedule urgent appointment within 24 hours")
        recommended_actions.append("Monitor symptoms closely")
    else:
        recommended_actions.append("Schedule regular appointment")
        recommended_actions.append("Rest and stay hydrated")
   
    if request.oxygen_saturation < 95:
        recommended_actions.append("Monitor oxygen saturation regularly")
   
    if request.temperature > 38.5:
        recommended_actions.append("Take fever-reducing medication if needed")
   
    diagnosis_data = {
        "patient_id": request.patient_id,
        "symptoms": request.symptoms,
        "chief_complaint": request.chief_complaint,
        "symptom_duration": request.symptom_duration,
        "symptom_severity": request.symptom_severity,
        "temperature": request.temperature,
        "blood_pressure": f"{request.blood_pressure_systolic}/{request.blood_pressure_diastolic}",
        "heart_rate": request.heart_rate,
        "oxygen_saturation": request.oxygen_saturation,
        "respiratory_rate": request.respiratory_rate,
        "weight": request.weight,
        "height": request.height,
        "bmi": bmi,
        "bmi_category": bmi_category,
        "risk_score": risk_score,
        "risk_category": risk_category,
        "risk_factors": risk_factors,
        "suggested_department": suggested_department,
        "recommended_actions": recommended_actions,
        "created_at": datetime.now().isoformat()
    }
    diagnosis = storage.add_diagnosis(diagnosis_data)
    return {"success": True, "diagnosis": diagnosis}



"""
Replace the existing vision endpoints with these updated versions
"""

# ============================================
# ✅ UPDATED COMPUTER VISION APIs WITH FALLBACK
# ============================================

@app.post("/api/vision/waiting-room")
async def analyze_waiting_room(image: UploadFile = File(...)):
    """
    ✅ UPDATED: Analyze waiting room with automatic fallback
    Priority: VNPT → Hugging Face → Demo
    """
    try:
        image_data = await image.read()
        
        # Try VNPT first
        if VNPT_SERVICES_AVAILABLE:
            try:
                print("🔍 Trying VNPT SmartVision...")
                result = await vnpt_smartvision_service.analyze_waiting_room(image_data)
                
                if result.get("success"):
                    print("✅ VNPT succeeded")
                    # Log to storage
                    storage.add_vision_log({
                        "type": "waiting_room",
                        "people_count": result["data"]["people_count"],
                        "status": result["data"]["status"],
                        "provider": "VNPT"
                    })
                    result["provider"] = "VNPT"
                    return result
                else:
                    print(f"⚠️ VNPT failed: {result.get('error')}")
            except Exception as e:
                print(f"❌ VNPT error: {str(e)}")
        
        # Fallback to Hugging Face
        if HF_VISION_AVAILABLE:
            try:
                print("🔍 Trying Hugging Face...")
                result = await huggingface_vision_service.analyze_waiting_room(image_data)
                
                if result.get("success"):
                    print("✅ Hugging Face succeeded")
                    # Log to storage
                    storage.add_vision_log({
                        "type": "waiting_room",
                        "people_count": result["data"]["people_count"],
                        "status": result["data"]["status"],
                        "provider": "HuggingFace"
                    })
                    result["provider"] = "HuggingFace"
                    return result
                else:
                    print(f"⚠️ Hugging Face failed: {result.get('error')}")
                    # If model is loading, return retry message
                    if result.get("retry"):
                        return {
                            "success": False,
                            "error": "Model is loading",
                            "message": "AI model đang khởi động, vui lòng thử lại sau 20 giây",
                            "retry_after": 20,
                            "provider": "HuggingFace"
                        }
            except Exception as e:
                print(f"❌ Hugging Face error: {str(e)}")
        
        # Final fallback to demo mode
        print("ℹ️ Using demo mode")
        return {
            "success": True,
            "data": {
                "people_count": 5,
                "status": "moderate",
                "message": "Phòng chờ đông vừa (Demo mode)",
                "detections": []
            },
            "provider": "Demo"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vision analysis error: {str(e)}")


@app.post("/api/vision/parking")
async def monitor_parking(image: UploadFile = File(...)):
    """
    ✅ UPDATED: Monitor parking with automatic fallback
    Priority: VNPT → Hugging Face → Demo
    """
    try:
        image_data = await image.read()
        
        # Try VNPT first
        if VNPT_SERVICES_AVAILABLE:
            try:
                print("🔍 Trying VNPT SmartVision...")
                result = await vnpt_smartvision_service.parking_lot_monitoring(image_data)
                
                if result.get("success"):
                    print("✅ VNPT succeeded")
                    # Log to storage
                    storage.add_vision_log({
                        "type": "parking",
                        "vehicle_count": result["data"]["total_vehicles"],
                        "vehicle_types": result["data"]["vehicle_types"],
                        "provider": "VNPT"
                    })
                    result["provider"] = "VNPT"
                    return result
                else:
                    print(f"⚠️ VNPT failed: {result.get('error')}")
            except Exception as e:
                print(f"❌ VNPT error: {str(e)}")
        
        # Fallback to Hugging Face
        if HF_VISION_AVAILABLE:
            try:
                print("🔍 Trying Hugging Face...")
                result = await huggingface_vision_service.parking_lot_monitoring(image_data)
                
                if result.get("success"):
                    print("✅ Hugging Face succeeded")
                    # Log to storage
                    storage.add_vision_log({
                        "type": "parking",
                        "vehicle_count": result["data"]["total_vehicles"],
                        "vehicle_types": result["data"]["vehicle_types"],
                        "provider": "HuggingFace"
                    })
                    result["provider"] = "HuggingFace"
                    return result
                else:
                    print(f"⚠️ Hugging Face failed: {result.get('error')}")
                    # If model is loading, return retry message
                    if result.get("retry"):
                        return {
                            "success": False,
                            "error": "Model is loading",
                            "message": "AI model đang khởi động, vui lòng thử lại sau 20 giây",
                            "retry_after": 20,
                            "provider": "HuggingFace"
                        }
            except Exception as e:
                print(f"❌ Hugging Face error: {str(e)}")
        
        # Final fallback to demo mode
        print("ℹ️ Using demo mode")
        return {
            "success": True,
            "data": {
                "total_vehicles": 12,
                "vehicle_types": {"car": 8, "motorcycle": 4},
                "message": "Phát hiện 12 phương tiện (Demo mode)",
                "detections": []
            },
            "provider": "Demo"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vision analysis error: {str(e)}")


@app.post("/api/vision/count-queue")
async def count_queue(
    image: UploadFile = File(...),
    location: str = Form("Registration")
):
    """
    ✅ UPDATED: Count people in queue with fallback
    """
    try:
        image_data = await image.read()
        
        # Try VNPT first
        if VNPT_SERVICES_AVAILABLE:
            try:
                result = await vnpt_smartvision_service.count_people_in_queue(image_data, location)
                if result.get("success"):
                    result["provider"] = "VNPT"
                    return result
            except Exception as e:
                print(f"VNPT error: {str(e)}")
        
        # Fallback to Hugging Face
        if HF_VISION_AVAILABLE:
            try:
                result = await huggingface_vision_service.count_people_in_queue(image_data, location)
                if result.get("success"):
                    result["provider"] = "HuggingFace"
                    return result
            except Exception as e:
                print(f"Hugging Face error: {str(e)}")
        
        # Demo fallback
        return {
            "success": True,
            "data": {
                "queue_count": 3,
                "location": location,
                "estimated_wait_minutes": 15,
                "message": f"Có 3 người đang xếp hàng tại {location} (Demo)"
            },
            "provider": "Demo"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/vision/providers")
async def get_vision_providers():
    """
    ✅ NEW: Check available vision providers and their status
    """
    providers_status = {
        "vnpt": {
            "available": VNPT_SERVICES_AVAILABLE,
            "priority": 1,
            "name": "VNPT SmartVision",
            "features": ["people_detection", "vehicle_detection", "face_detection", "liveness_check"]
        },
        "huggingface": {
            "available": HF_VISION_AVAILABLE,
            "priority": 2,
            "name": "Hugging Face AI",
            "features": ["people_detection", "vehicle_detection", "object_detection"]
        },
        "demo": {
            "available": True,
            "priority": 3,
            "name": "Demo Mode",
            "features": ["mock_data"]
        }
    }
    
    # Determine active provider
    active = "demo"
    if VNPT_SERVICES_AVAILABLE:
        active = "vnpt"
    elif HF_VISION_AVAILABLE:
        active = "huggingface"
    
    return {
        "providers": providers_status,
        "active_provider": active,
        "fallback_enabled": True
    }


# ==============================================================================
# REPLACE THIS SECTION IN main.py (around line 25-45)
# ==============================================================================

# Import VNPT Services
VNPT_SERVICES_AVAILABLE = False
try:
    from app.services.vnpt_ekyc_service import vnpt_ekyc_service
    from app.services.vnpt_smartbot_service import vnpt_smartbot_service
    from app.services.vnpt_smartvision_service import vnpt_smartvision_service
    from app.services.vnpt_smartreader_service import vnpt_smartreader_service
    from app.services.notification_service import notification_service
    VNPT_SERVICES_AVAILABLE = True
    print("✅ VNPT Services imported successfully!")
except ImportError as e:
    print(f"❌ VNPT Services import FAILED: {str(e)}")
    print("   → Kiểm tra: File tồn tại chưa? Path đúng chưa? Syntax lỗi?")

# ✅ NEW: Import YOLOv8 instead of Hugging Face

# ==============================================================================
# ALSO UPDATE THE VISION ENDPOINTS (around line 550-650)
# ==============================================================================

@app.post("/api/vision/analyze-frame")
async def analyze_frame(
    image: UploadFile = File(...),
    analysis_type: str = Form("people")  # people or vehicle
):
    try:
        image_data = await image.read()
        print(f"📥 Received image: {len(image_data)} bytes, type: {analysis_type}")

        if analysis_type == "vehicle":
            # --- VNPT ---
            if VNPT_SERVICES_AVAILABLE:
                try:
                    print("🔄 Trying VNPT SmartVision - Parking lot...")
                    result = await vnpt_smartvision_service.parking_lot_monitoring(image_data)
                    if result.get("success"):
                        result["provider"] = "VNPT"
                        print("✅ VNPT SUCCESS - Vehicle detection")
                        return result
                    else:
                        print(f"⚠️ VNPT returned failure: {result.get('error')}")
                except Exception as e:
                    print(f"❌ VNPT ERROR (vehicle): {str(e)}")

            # --- YOLOv8 ---
            if YOLO_AVAILABLE:
                try:
                    print("🔄 Trying YOLOv8 - Parking lot...")
                    result = await yolov8_vision_service.parking_lot_monitoring(image_data)
                    if result.get("success"):
                        result["provider"] = "YOLOv8"
                        print("✅ YOLOv8 SUCCESS - Vehicle detection")
                        return result
                    else:
                        print(f"⚠️ YOLOv8 returned failure: {result.get('error')}")
                except Exception as e:
                    print(f"❌ YOLOv8 ERROR (vehicle): {str(e)}")

            print("⚠️ All providers failed → Using DEMO data (vehicle)")
            return {
                "success": True,
                "data": {"total_vehicles": 8, "vehicle_types": {"car": 5, "motorcycle": 3}},
                "provider": "Demo"
            }

        else:  # people detection
            # --- VNPT ---
            if VNPT_SERVICES_AVAILABLE:
                try:
                    print("🔄 Trying VNPT SmartVision - Waiting room...")
                    result = await vnpt_smartvision_service.analyze_waiting_room(image_data)
                    if result.get("success"):
                        result["provider"] = "VNPT"
                        print("✅ VNPT SUCCESS - People detection")
                        return result
                    else:
                        print(f"⚠️ VNPT returned failure: {result.get('error')}")
                except Exception as e:
                    print(f"❌ VNPT ERROR (people): {str(e)}")

            # --- YOLOv8 ---
            if YOLO_AVAILABLE:
                try:
                    print("🔄 Trying YOLOv8 - Waiting room...")
                    result = await yolov8_vision_service.analyze_waiting_room(image_data)
                    if result.get("success"):
                        result["provider"] = "YOLOv8"
                        print("✅ YOLOv8 SUCCESS - People detection")
                        return result
                    else:
                        print(f"⚠️ YOLOv8 returned failure: {result.get('error')}")
                except Exception as e:
                    print(f"❌ YOLOv8 ERROR (people): {str(e)}")

            print("⚠️ All providers failed → Using DEMO data (people)")
            return {
                "success": True,
                "data": {"people_count": 5, "status": "moderate"},
                "provider": "Demo"
            }

    except Exception as e:
        print(f"💥 Critical error in analyze-frame: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/vision/providers")
async def get_vision_providers():
    """Check available vision providers and their status"""
    providers_status = {
        "vnpt": {
            "available": VNPT_SERVICES_AVAILABLE,
            "priority": 1,
            "name": "VNPT SmartVision",
            "features": ["people_detection", "vehicle_detection", "face_detection"]
        },
        "yolov8": {
            "available": YOLO_AVAILABLE,
            "priority": 2,
            "name": "YOLOv8 Local",
            "features": ["people_detection", "vehicle_detection", "fast_inference"]
        },
        "demo": {
            "available": True,
            "priority": 3,
            "name": "Demo Mode",
            "features": ["mock_data"]
        }
    }
    
    # Determine active provider
    active = "demo"
    if VNPT_SERVICES_AVAILABLE:
        active = "vnpt"
    elif YOLO_AVAILABLE:
        active = "yolov8"
    
    return {
        "providers": providers_status,
        "active_provider": active,
        "fallback_enabled": True
    }

@app.get("/api/diagnosis/patient/{patient_id}")
async def get_patient_diagnoses(patient_id: str):
    all_diagnoses = storage.get_diagnoses()
    patient_diagnoses = [d for d in all_diagnoses if d.get('patient_id') == patient_id]
    return {"diagnoses": patient_diagnoses, "total": len(patient_diagnoses)}
# ============================================
# LAB TESTS APIs
# ============================================
@app.post("/api/lab-tests")
async def create_lab_test(request: LabTestCreateRequest):
    test_data = {
        "patient_id": request.patient_id,
        "test_name": request.test_name,
        "test_type": request.test_type,
        "clinical_info": request.clinical_info,
        "status": "pending",
        "order_date": datetime.now().isoformat()
    }
    test = storage.add_lab_test(test_data)
    return {"success": True, "test": test}
@app.get("/api/lab-tests/patient/{patient_id}")
async def get_patient_lab_tests(patient_id: str):
    all_tests = storage.get_lab_tests()
    patient_tests = [t for t in all_tests if t.get('patient_id') == patient_id]
    return {"tests": patient_tests, "total": len(patient_tests)}
@app.put("/api/lab-tests/{test_id}")
async def update_lab_test(test_id: str, updates: dict):
    test = storage.update_lab_test(test_id, updates)
    if not test:
        raise HTTPException(status_code=404, detail="Lab test not found")
    # If status changed to completed, send notification
    if "status" in updates and updates["status"] == "completed":
        patient = storage.get_patient(test["patient_id"])
        if patient:
            notification_data = {
                "patient_id": test["patient_id"],
                "title": "Lab Test Results Available",
                "message": f"Your {test['test_name']} results are now available.",
                "type": "test_results",
                "priority": "normal",
                "is_read": False,
                "created_at": datetime.now().isoformat()
            }
            storage.add_notification(notification_data)
            recipient = {
                "email": patient.get("email"),
                "phone": patient.get("phone_number")
            }
            channels = []
            if recipient["email"]:
                channels.append("email")
            if recipient["phone"]:
                channels.append("sms")
            if channels:
                data = {
                    "patient_name": patient["full_name"],
                    "test_name": test["test_name"],
                    "result_url": f"http://localhost:3000/lab-results/{test_id}"
                }
                await notification_service.send_notification(
                    channels=channels,
                    recipient=recipient,
                    notification_type="test_results",
                    data=data
                )
    return {"success": True, "test": test}
# ============================================
# PRESCRIPTIONS APIs
# ============================================
@app.post("/api/prescriptions")
async def create_prescription(request: PrescriptionCreateRequest):
    prescription_data = {
        "patient_id": request.patient_id,
        "doctor_id": request.doctor_id,
        "diagnosis_text": request.diagnosis_text,
        "medications": request.medications,
        "status": "active",
        "prescription_date": datetime.now().isoformat()
    }
    prescription = storage.add_prescription(prescription_data)
    return {"success": True, "prescription": prescription}
@app.get("/api/prescriptions/patient/{patient_id}")
async def get_patient_prescriptions(patient_id: str):
    all_prescriptions = storage.get_prescriptions()
    patient_prescriptions = [p for p in all_prescriptions if p.get('patient_id') == patient_id]
    return {"prescriptions": patient_prescriptions, "total": len(patient_prescriptions)}
# ============================================
# NOTIFICATIONS APIs
# ============================================
@app.post("/api/notifications")
async def create_notification(request: NotificationCreateRequest):
    notification_data = {
        "patient_id": request.patient_id,
        "doctor_id": request.doctor_id,
        "title": request.title,
        "message": request.message,
        "type": request.type,
        "priority": request.priority,
        "is_read": False,
        "created_at": datetime.now().isoformat()
    }
    notification = storage.add_notification(notification_data)
    # Use notification_service
    recipient = {}
    full_name = ""
    if request.patient_id:
        user = storage.get_patient(request.patient_id)
        if user:
            recipient = {
                "email": user.get("email"),
                "phone": user.get("phone_number")
            }
            full_name = user.get("full_name", "")
    elif request.doctor_id:
        user = storage.get_doctor(request.doctor_id)
        if user:
            recipient = {
                "email": user.get("email"),
                "phone": user.get("phone_number")
            }
            full_name = user.get("full_name", "")
    channels = []
    if recipient.get("email"):
        channels.append("email")
    if recipient.get("phone"):
        channels.append("sms")
    if channels:
        data = {
            "title": request.title,
            "body": request.message,
            "patient_name": full_name if request.patient_id else "",
            "doctor_name": full_name if request.doctor_id else ""
        }
        await notification_service.send_notification(
            channels=channels,
            recipient=recipient,
            notification_type=request.type,
            data=data
        )
    return {"success": True, "notification": notification}
@app.get("/api/notifications/{role}/{user_id}")
async def get_notifications(role: str, user_id: str, limit: int = 20):
    all_notifications = storage.get_notifications()
    if role == "patient":
        user_notifications = [n for n in all_notifications if n.get('patient_id') == user_id]
    else:
        user_notifications = [n for n in all_notifications if n.get('doctor_id') == user_id]
   
    user_notifications.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    return {
        "notifications": user_notifications[:limit],
        "total": len(user_notifications),
        "unread": sum(1 for n in user_notifications if not n.get('is_read'))
    }
@app.get("/api/notifications/unread-count/{role}/{user_id}")
async def get_unread_count(role: str, user_id: str):
    all_notifications = storage.get_notifications()
    if role == "patient":
        user_notifications = [n for n in all_notifications if n.get('patient_id') == user_id]
    else:
        user_notifications = [n for n in all_notifications if n.get('doctor_id') == user_id]
   
    unread = sum(1 for n in user_notifications if not n.get('is_read'))
    return {"unread_count": unread}
@app.put("/api/notifications/{notification_id}/read")
async def mark_notification_read(notification_id: str):
    notification = storage.update_notification(notification_id, {"is_read": True})
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"success": True}
# ============================================
# DASHBOARD APIs
# ============================================
@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    stats = storage.get_stats()
    return stats
@app.get("/api/dashboard/queue")
async def get_queue_status():
    appointments = storage.get_appointments()
    emergency = sum(1 for a in appointments if a.get('priority') == 'emergency')
    high = sum(1 for a in appointments if a.get('priority') == 'high')
    normal = len(appointments) - emergency - high
    return {
        "total": len(appointments),
        "emergency": emergency,
        "high": high,
        "normal": normal,
        "avg_wait_time_minutes": 12
    }
@app.get("/api/dashboard/vision-logs")
async def get_vision_logs(limit: int = 20):
    logs = storage.get_vision_logs(limit=limit)
    return {"logs": logs}
# ============================================
# DEPARTMENTS APIs
# ============================================
@app.get("/api/departments")
async def get_departments():
    departments = storage.get_departments()
    return {"departments": departments, "total": len(departments)}
# ============================================
# PATIENT RECORDS APIs
# ============================================
@app.get("/api/patients/{patient_id}/records")
async def get_patient_all_records(patient_id: str):
    """Get all medical records for a patient"""
    records = storage.get_patient_records(patient_id)
    return {
        "patient_id": patient_id,
        "records": records,
        "summary": {
            "total_appointments": len(records['appointments']),
            "total_diagnoses": len(records['diagnoses']),
            "total_lab_tests": len(records['lab_tests']),
            "total_prescriptions": len(records['prescriptions'])
        }
    }
# ============================================
# RUN SERVER
# ============================================
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )