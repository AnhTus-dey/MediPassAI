"""
Extended JSON-based storage for MediPass AI
Supports all features with separate JSON files
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

class JSONStorage:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize all files
        self.patients_file = self.data_dir / "patients.json"
        self.doctors_file = self.data_dir / "doctors.json"
        self.appointments_file = self.data_dir / "appointments.json"
        self.triage_file = self.data_dir / "triage_records.json"
        self.diagnosis_file = self.data_dir / "diagnoses.json"
        self.lab_tests_file = self.data_dir / "lab_tests.json"
        self.imaging_file = self.data_dir / "medical_imaging.json"
        self.prescriptions_file = self.data_dir / "prescriptions.json"
        self.invoices_file = self.data_dir / "invoices.json"
        self.payments_file = self.data_dir / "payments.json"
        self.notifications_file = self.data_dir / "notifications.json"
        self.departments_file = self.data_dir / "departments.json"
        self.vision_file = self.data_dir / "vision_logs.json"
        self.symptom_analyses_file = self.data_dir / "symptom_analyses.json"  # ✅ THÊM
        
        self._ensure_files()
    
    def _ensure_files(self):
        """Create empty JSON files if they don't exist"""
        all_files = [
            self.patients_file, self.doctors_file, self.appointments_file,
            self.triage_file, self.diagnosis_file, self.lab_tests_file,
            self.imaging_file, self.prescriptions_file, self.invoices_file,
            self.payments_file, self.notifications_file, self.departments_file,
            self.vision_file, self.symptom_analyses_file
        ]
        for file in all_files:
            if not file.exists():
                file.write_text('[]')
                print(f"✅ Created: {file.name}")
    
    def _read_file(self, filepath: Path) -> List[Dict]:
        """Read JSON file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Error reading {filepath.name}: {e}")
            return []
    
    def _write_file(self, filepath: Path, data: List[Dict]):
        """Write JSON file"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Error writing {filepath.name}: {e}")
    
    # ============================================
    # PATIENTS
    # ============================================
    
    def get_patients(self) -> List[Dict]:
        return self._read_file(self.patients_file)
    
    def get_patient(self, patient_id: str) -> Optional[Dict]:
        patients = self.get_patients()
        for p in patients:
            if p.get('id') == patient_id:
                return p
        return None
    
    def add_patient(self, patient: Dict) -> Dict:
        patients = self.get_patients()
        if 'id' not in patient:
            patient['id'] = f"P{len(patients) + 1:04d}"
        patient['created_at'] = datetime.now().isoformat()
        patients.append(patient)
        self._write_file(self.patients_file, patients)
        return patient
    
    def update_patient(self, patient_id: str, updates: Dict) -> Optional[Dict]:
        patients = self.get_patients()
        for i, p in enumerate(patients):
            if p.get('id') == patient_id:
                p.update(updates)
                p['updated_at'] = datetime.now().isoformat()
                patients[i] = p
                self._write_file(self.patients_file, patients)
                return p
        return None
    
    # ============================================
    # DOCTORS
    # ============================================
    
    def get_doctors(self) -> List[Dict]:
        return self._read_file(self.doctors_file)
    
    def get_doctor(self, doctor_id: str) -> Optional[Dict]:
        doctors = self.get_doctors()
        for d in doctors:
            if d.get('id') == doctor_id or d.get('doctor_id') == doctor_id:
                return d
        return None
    
    def add_doctor(self, doctor: Dict) -> Dict:
        doctors = self.get_doctors()
        if 'id' not in doctor:
            doctor['id'] = f"D{len(doctors) + 1:04d}"
        if 'doctor_id' not in doctor:
            doctor['doctor_id'] = f"DOC{len(doctors) + 1:03d}"
        doctor['created_at'] = datetime.now().isoformat()
        doctors.append(doctor)
        self._write_file(self.doctors_file, doctors)
        return doctor
    
    def update_doctor(self, doctor_id: str, updates: Dict) -> Optional[Dict]:
        doctors = self.get_doctors()
        for i, d in enumerate(doctors):
            if d.get('id') == doctor_id or d.get('doctor_id') == doctor_id:
                d.update(updates)
                d['updated_at'] = datetime.now().isoformat()
                doctors[i] = d
                self._write_file(self.doctors_file, doctors)
                return d
        return None
    
    # ============================================
    # APPOINTMENTS
    # ============================================
    
    def get_appointments(self) -> List[Dict]:
        return self._read_file(self.appointments_file)
    
    def get_appointment(self, appointment_id: str) -> Optional[Dict]:
        appointments = self.get_appointments()
        for a in appointments:
            if a.get('id') == appointment_id:
                return a
        return None
    
    def add_appointment(self, appointment: Dict) -> Dict:
        appointments = self.get_appointments()
        if 'id' not in appointment:
            appointment['id'] = f"A{len(appointments) + 1:04d}"
        appointment['created_at'] = datetime.now().isoformat()
        appointments.append(appointment)
        self._write_file(self.appointments_file, appointments)
        return appointment
    
    def update_appointment(self, appointment_id: str, updates: Dict) -> Optional[Dict]:
        appointments = self.get_appointments()
        for i, a in enumerate(appointments):
            if a.get('id') == appointment_id:
                a.update(updates)
                a['updated_at'] = datetime.now().isoformat()
                appointments[i] = a
                self._write_file(self.appointments_file, appointments)
                return a
        return None
    
    # ============================================
    # TRIAGE RECORDS
    # ============================================
    
    def get_triage_records(self) -> List[Dict]:
        return self._read_file(self.triage_file)
    
    def add_triage_record(self, record: Dict) -> Dict:
        records = self.get_triage_records()
        if 'id' not in record:
            record['id'] = f"T{len(records) + 1:04d}"
        record['created_at'] = datetime.now().isoformat()
        records.append(record)
        self._write_file(self.triage_file, records)
        return record
    
    # ============================================
    # DIAGNOSES
    # ============================================
    
    def get_diagnoses(self) -> List[Dict]:
        return self._read_file(self.diagnosis_file)
    
    def add_diagnosis(self, diagnosis: Dict) -> Dict:
        diagnoses = self.get_diagnoses()
        if 'id' not in diagnosis:
            diagnosis['id'] = f"DG{len(diagnoses) + 1:04d}"
        diagnosis['created_at'] = datetime.now().isoformat()
        diagnoses.append(diagnosis)
        self._write_file(self.diagnosis_file, diagnoses)
        return diagnosis
    
    # ============================================
    # LAB TESTS
    # ============================================
    
    def get_lab_tests(self) -> List[Dict]:
        return self._read_file(self.lab_tests_file)
    
    def add_lab_test(self, test: Dict) -> Dict:
        tests = self.get_lab_tests()
        if 'id' not in test:
            test['id'] = f"LT{len(tests) + 1:04d}"
        if 'test_number' not in test:
            test['test_number'] = f"LAB{datetime.now().strftime('%Y%m%d%H%M%S')}"
        test['created_at'] = datetime.now().isoformat()
        tests.append(test)
        self._write_file(self.lab_tests_file, tests)
        return test
    
    def update_lab_test(self, test_id: str, updates: Dict) -> Optional[Dict]:
        tests = self.get_lab_tests()
        for i, t in enumerate(tests):
            if t.get('id') == test_id:
                t.update(updates)
                t['updated_at'] = datetime.now().isoformat()
                tests[i] = t
                self._write_file(self.lab_tests_file, tests)
                return t
        return None
    
    # ============================================
    # MEDICAL IMAGING
    # ============================================
    
    def get_imagings(self) -> List[Dict]:
        return self._read_file(self.imaging_file)
    
    def add_imaging(self, imaging: Dict) -> Dict:
        imagings = self.get_imagings()
        if 'id' not in imaging:
            imaging['id'] = f"IMG{len(imagings) + 1:04d}"
        if 'imaging_number' not in imaging:
            imaging['imaging_number'] = f"IMG{datetime.now().strftime('%Y%m%d%H%M%S')}"
        imaging['created_at'] = datetime.now().isoformat()
        imagings.append(imaging)
        self._write_file(self.imaging_file, imagings)
        return imaging
    
    # ============================================
    # PRESCRIPTIONS
    # ============================================
    
    def get_prescriptions(self) -> List[Dict]:
        return self._read_file(self.prescriptions_file)
    
    def add_prescription(self, prescription: Dict) -> Dict:
        prescriptions = self.get_prescriptions()
        if 'id' not in prescription:
            prescription['id'] = f"RX{len(prescriptions) + 1:04d}"
        if 'prescription_number' not in prescription:
            prescription['prescription_number'] = f"RX{datetime.now().strftime('%Y%m%d%H%M%S')}"
        prescription['created_at'] = datetime.now().isoformat()
        prescriptions.append(prescription)
        self._write_file(self.prescriptions_file, prescriptions)
        return prescription
    
    # ============================================
    # INVOICES
    # ============================================
    
    def get_invoices(self) -> List[Dict]:
        return self._read_file(self.invoices_file)
    
    def add_invoice(self, invoice: Dict) -> Dict:
        invoices = self.get_invoices()
        if 'id' not in invoice:
            invoice['id'] = f"INV{len(invoices) + 1:04d}"
        if 'invoice_number' not in invoice:
            invoice['invoice_number'] = f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}"
        invoice['created_at'] = datetime.now().isoformat()
        invoices.append(invoice)
        self._write_file(self.invoices_file, invoices)
        return invoice
    
    # ============================================
    # PAYMENTS
    # ============================================
    
    def get_payments(self) -> List[Dict]:
        return self._read_file(self.payments_file)
    
    def add_payment(self, payment: Dict) -> Dict:
        payments = self.get_payments()
        if 'id' not in payment:
            payment['id'] = f"PAY{len(payments) + 1:04d}"
        if 'payment_number' not in payment:
            payment['payment_number'] = f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}"
        payment['created_at'] = datetime.now().isoformat()
        payments.append(payment)
        self._write_file(self.payments_file, payments)
        return payment
    
    # ============================================
    # NOTIFICATIONS
    # ============================================
    
    def get_notifications(self) -> List[Dict]:
        return self._read_file(self.notifications_file)
    
    def add_notification(self, notification: Dict) -> Dict:
        notifications = self.get_notifications()
        if 'id' not in notification:
            notification['id'] = f"N{len(notifications) + 1:04d}"
        notification['created_at'] = datetime.now().isoformat()
        notifications.append(notification)
        self._write_file(self.notifications_file, notifications)
        return notification
    
    def update_notification(self, notification_id: str, updates: Dict) -> Optional[Dict]:
        notifications = self.get_notifications()
        for i, n in enumerate(notifications):
            if n.get('id') == notification_id:
                n.update(updates)
                notifications[i] = n
                self._write_file(self.notifications_file, notifications)
                return n
        return None
    
    # ============================================
    # DEPARTMENTS
    # ============================================
    
    def get_departments(self) -> List[Dict]:
        return self._read_file(self.departments_file)
    
    def add_department(self, department: Dict) -> Dict:
        departments = self.get_departments()
        if 'id' not in department:
            department['id'] = len(departments) + 1
        department['created_at'] = datetime.now().isoformat()
        departments.append(department)
        self._write_file(self.departments_file, departments)
        return department
    
    # ============================================
    # VISION LOGS
    # ============================================
    
    def get_vision_logs(self, limit: int = 100) -> List[Dict]:
        logs = self._read_file(self.vision_file)
        return logs[-limit:]
    
    def add_vision_log(self, log: Dict) -> Dict:
        logs = self._read_file(self.vision_file)
        log['timestamp'] = datetime.now().isoformat()
        logs.append(log)
        
        # Keep only last 1000 logs
        if len(logs) > 1000:
            logs = logs[-1000:]
        
        self._write_file(self.vision_file, logs)
        return log
    
    # ============================================
    # STATS & QUERIES
    # ============================================
    
    def get_stats(self) -> Dict:
        """Get dashboard stats"""
        patients = self.get_patients()
        appointments = self.get_appointments()
        triage_records = self.get_triage_records()
        symptom_analyses = self.get_symptom_analyses()
        
        today = datetime.now().date().isoformat()
        today_patients = sum(1 for p in patients 
                            if p.get('created_at', '')[:10] == today)
        today_appointments = sum(1 for a in appointments 
                                if a.get('created_at', '')[:10] == today)
        today_symptom_checks = sum(1 for s in symptom_analyses
                                   if s.get('created_at', '')[:10] == today)
                                   
        return {
            'total_patients': len(patients),
            'today_patients': today_patients,
            'total_appointments': len(appointments),
            'today_appointments': today_appointments,
            'total_triage': len(triage_records),
            'total_symptom_checks': len(symptom_analyses),  
            'today_symptom_checks': today_symptom_checks,
            'avg_wait_time': 15
        }
    
    def get_patient_records(self, patient_id: str) -> Dict:
        """Get all records for a patient"""
        return {
            'appointments': [a for a in self.get_appointments() if a.get('patient_id') == patient_id],
            'diagnoses': [d for d in self.get_diagnoses() if d.get('patient_id') == patient_id],
            'symptom_analyses': [s for s in self.get_symptom_analyses(patient_id)],  # ✅ THÊM
            'lab_tests': [t for t in self.get_lab_tests() if t.get('patient_id') == patient_id],
            'imagings': [i for i in self.get_imagings() if i.get('patient_id') == patient_id],
            'prescriptions': [p for p in self.get_prescriptions() if p.get('patient_id') == patient_id],
            'payments': [p for p in self.get_payments() if p.get('patient_id') == patient_id]
        }
        # ============================================
        # SYMPTOM ANALYSES (NEW)
        # ============================================

    def get_symptom_analyses(self, patient_id: str = None) -> List[Dict]:
        """Get symptom analyses, optionally filtered by patient"""
        analyses = self._read_file(self.symptom_analyses_file)
    
        if patient_id:
          return [a for a in analyses if a.get('patient_id') == patient_id]
    
        return analyses

    def get_symptom_analysis(self, analysis_id: str) -> Optional[Dict]:
        """Get single symptom analysis by ID"""
        analyses = self._read_file(self.symptom_analyses_file)
    
        for a in analyses:
            if a.get('id') == analysis_id:
                return a
    
        return None

    def add_symptom_analysis(self, analysis: Dict) -> Dict:
        """Add new symptom analysis"""
        analyses = self._read_file(self.symptom_analyses_file)
    
        if 'id' not in analysis:
            analysis['id'] = f"SYM{len(analyses) + 1:04d}"
    
        analysis['created_at'] = datetime.now().isoformat()
        analyses.append(analysis)
    
        self._write_file(self.symptom_analyses_file, analyses)
        return analysis

    def update_symptom_analysis(self, analysis_id: str, updates: Dict) -> Optional[Dict]:
        """Update symptom analysis"""
        analyses = self._read_file(self.symptom_analyses_file)
    
        for i, a in enumerate(analyses):
            if a.get('id') == analysis_id:
                a.update(updates)
                a['updated_at'] = datetime.now().isoformat()
                analyses[i] = a
                self._write_file(self.symptom_analyses_file, analyses)
                return a
    
        return None

    def get_latest_symptom_analysis(self, patient_id: str) -> Optional[Dict]:
        """Get most recent symptom analysis for a patient"""
        analyses = self.get_symptom_analyses(patient_id)
    
        if not analyses:
            return None
    
        # Sort by created_at descending
        analyses.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        return analyses[0]
    

# Global storage instance
storage = JSONStorage()