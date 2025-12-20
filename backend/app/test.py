# test_main_simple.py
# Script test đơn giản cho MediPass AI API, chạy như Python bình thường
# Không dùng pytest hoặc unittest, chỉ dùng assert và print kết quả
# Chạy bằng lệnh: python test_main_simple.py
# Nếu có lỗi (assert fail), script sẽ crash với traceback; nếu ok, print PASSED

from fastapi.testclient import TestClient
from main import app  # Import app từ main.py (đảm bảo cùng folder)

client = TestClient(app)

# Hàm helper để test và print
def test_endpoint(method, url, expected_status=200, payload=None, files=None, data=None, check_key=None, check_value=None):
    if method == 'GET':
        response = client.get(url)
    elif method == 'POST':
        response = client.post(url, json=payload, files=files, data=data)
    else:
        raise ValueError("Method not supported")
    
    print(f"Testing {method} {url}...")
    assert response.status_code == expected_status, f"Failed: Status {response.status_code} != {expected_status}"
    
    if check_key:
        data = response.json()
        assert check_key in data, f"Failed: Key '{check_key}' not in response"
        if check_value:
            assert data[check_key] == check_value, f"Failed: Value {data[check_key]} != {check_value}"
    
    print("PASSED")

# Chạy các test
try:
    # Test root
    test_endpoint('GET', '/', check_key='app', check_value='MediPass AI')

    # Test health
    test_endpoint('GET', '/api/health', check_key='status', check_value='healthy')

    # Test register
    register_payload = {
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "testpass",
        "role": "patient",
        "full_name": "Test User"
    }
    test_endpoint('POST', '/api/auth/register', payload=register_payload, check_key='success', check_value=True)

    # Test login
    login_payload = {
        "email": "testuser@example.com",
        "password": "testpass"
    }
    test_endpoint('POST', '/api/auth/login', payload=login_payload, check_key='success', check_value=True)

    # Test create patient
    patient_payload = {
        "full_name": "Test Patient",
        "email": "testpatient@example.com",
        "phone_number": "+84999999999",
        "date_of_birth": "1990-01-01",
        "gender": "male",
        "address": "Test Address"
    }
    test_endpoint('POST', '/api/patients', payload=patient_payload, check_key='success', check_value=True)

    # Test get patients
    test_endpoint('GET', '/api/patients', check_key='total')

    # Test create doctor
    doctor_payload = {
        "full_name": "Dr. Test",
        "email": "drtest@example.com",
        "phone_number": "+84988888888",
        "specialization": "Test Specialty",
        "years_of_experience": 5
    }
    test_endpoint('POST', '/api/doctors', payload=doctor_payload, check_key='success', check_value=True)

    # Test get doctors
    test_endpoint('GET', '/api/doctors', check_key='total')

    # Test create appointment (adjust ID nếu cần)
    appointment_payload = {
        "patient_id": "P0001",
        "doctor_id": "D0001",
        "department": "INT",
        "appointment_date": "2025-01-01",
        "appointment_time": "10:00",
        "reason": "Test reason",
        "priority": "normal"
    }
    test_endpoint('POST', '/api/appointments', payload=appointment_payload, expected_status=200, check_key='success', check_value=True)  # Hoặc 404 nếu ID sai

    # Test get appointments
    test_endpoint('GET', '/api/appointments', check_key='total')

    # Test create diagnosis
    diagnosis_payload = {
        "patient_id": "P0001",
        "symptoms": "Test symptoms",
        "chief_complaint": "Test complaint",
        "symptom_duration": "Days",
        "symptom_severity": "Mild",
        "temperature": 37.5,
        "blood_pressure_systolic": 120,
        "blood_pressure_diastolic": 80,
        "heart_rate": 80,
        "oxygen_saturation": 98.0,
        "respiratory_rate": 16,
        "weight": 70.0,
        "height": 170.0
    }
    test_endpoint('POST', '/api/diagnosis', payload=diagnosis_payload, check_key='success', check_value=True)

    # Test analyze frame people
    files_people = {"image": ("test.jpg", b"fake_image_data", "image/jpeg")}
    data_people = {"analysis_type": "people"}
    test_endpoint('POST', '/api/vision/analyze-frame', files=files_people, data=data_people, check_key='success', check_value=True)

    # Test analyze frame vehicle
    files_vehicle = {"image": ("test.jpg", b"fake_image_data", "image/jpeg")}
    data_vehicle = {"analysis_type": "vehicle"}
    test_endpoint('POST', '/api/vision/analyze-frame', files=files_vehicle, data=data_vehicle, check_key='success', check_value=True)

    # Test eKYC
    ekyc_files = {
        "front_image": ("front.jpg", b"fake_front", "image/jpeg"),
        "back_image": ("back.jpg", b"fake_back", "image/jpeg"),
        "face_image": ("face.jpg", b"fake_face", "image/jpeg")
    }
    ekyc_data = {"card_type": 7}
    test_endpoint('POST', '/api/ekyc/verify-complete', files=ekyc_files, data=ekyc_data, check_key='success', check_value=True)

    # Test OCR
    ocr_files = {"image": ("insurance.jpg", b"fake_insurance", "image/jpeg")}
    test_endpoint('POST', '/api/ocr/insurance-card', files=ocr_files, check_key='success', check_value=True)

    print("\nAll tests PASSED successfully!")

except AssertionError as e:
    print(f"\nTest FAILED: {e}")
except Exception as e:
    print(f"\nCritical ERROR: {e}")