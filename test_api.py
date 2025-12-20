#!/usr/bin/env python3
"""
Test script for MediPass AI APIs
Run this after starting the backend server
"""
import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_health():
    """Test health endpoint"""
    print_section("1. Health Check")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_login():
    """Test login"""
    print_section("2. Login Test")
    
    # Admin login
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"username": "admin", "password": "admin123"}
    )
    print(f"Admin Login Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    return response.json().get("access_token")

def test_ekyc():
    """Test eKYC verification"""
    print_section("3. eKYC Verification (Mock)")
    
    # Mock data
    mock_data = {
        "citizen_id_image": "base64_mock_cccd_image",
        "face_image": "base64_mock_face_image"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/ekyc/verify",
        json=mock_data
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    return response.json()

def test_diagnosis(patient_id):
    """Test AI diagnosis"""
    print_section("4. AI Pre-Diagnosis")
    
    # Test case 1: Emergency
    emergency_case = {
        "patient_id": patient_id,
        "chief_complaint": "đau ngực trái dữ dội",
        "symptoms": ["chest pain", "difficulty breathing", "sweating"],
        "symptom_duration": "30 minutes",
        "symptom_severity": "Severe",
        "temperature": 37.2,
        "blood_pressure_systolic": 160,
        "blood_pressure_diastolic": 95,
        "heart_rate": 110,
        "oxygen_saturation": 92.0
    }
    
    print("\n📊 Test Case 1: EMERGENCY (Chest Pain)")
    response = requests.post(
        f"{BASE_URL}/api/diagnosis/analyze",
        json=emergency_case
    )
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Risk Score: {result.get('risk_score')}")
    print(f"Risk Category: {result.get('risk_category')}")
    print(f"Priority: {result.get('priority_level')}")
    print(f"Department: {result.get('suggested_department')}")
    print(f"AI Reasoning:\n{result.get('ai_reasoning')}")
    
    # Test case 2: Normal
    print("\n📊 Test Case 2: NORMAL (Common Cold)")
    normal_case = {
        "patient_id": patient_id,
        "chief_complaint": "sốt nhẹ và ho",
        "symptoms": ["fever", "cough", "runny nose"],
        "symptom_duration": "2 days",
        "symptom_severity": "Mild",
        "temperature": 37.8,
        "heart_rate": 75
    }
    
    response = requests.post(
        f"{BASE_URL}/api/diagnosis/analyze",
        json=normal_case
    )
    result = response.json()
    print(f"Risk Score: {result.get('risk_score')}")
    print(f"Risk Category: {result.get('risk_category')}")
    print(f"Priority: {result.get('priority_level')}")
    print(f"Department: {result.get('suggested_department')}")

def test_dashboard():
    """Test dashboard APIs"""
    print_section("5. Dashboard Statistics")
    
    # Get stats
    response = requests.get(f"{BASE_URL}/api/dashboard/stats")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    # Get queue
    print("\n📊 Queue Status:")
    response = requests.get(f"{BASE_URL}/api/dashboard/queue")
    print(json.dumps(response.json(), indent=2))

def test_emr():
    """Test EMR APIs"""
    print_section("6. EMR Management")
    
    # Get all patients
    response = requests.get(f"{BASE_URL}/api/emr/patients?limit=5")
    print(f"Status: {response.status_code}")
    patients = response.json()
    print(f"Total patients retrieved: {len(patients)}")
    
    if patients:
        print(f"\nFirst patient:")
        print(json.dumps(patients[0], indent=2, default=str))

def main():
    """Run all tests"""
    print("\n🚀 MediPass AI - API Test Suite")
    print("="*60)
    print(f"Target: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 1. Health check
        test_health()
        
        # 2. Login
        token = test_login()
        
        # 3. eKYC (will create a mock patient)
        ekyc_result = test_ekyc()
        patient_id = ekyc_result.get("patient_id")
        
        if patient_id:
            # 4. AI Diagnosis
            test_diagnosis(patient_id)
        
        # 5. Dashboard
        test_dashboard()
        
        # 6. EMR
        test_emr()
        
        print("\n" + "="*60)
        print("✅ All tests completed!")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to backend server")
        print(f"   Make sure the server is running at {BASE_URL}")
        print("   Run: cd backend && python -m app.main")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

if __name__ == "__main__":
    main()
