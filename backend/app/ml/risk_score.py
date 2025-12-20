"""
Risk Score Calculation Algorithm
Core AI for Pre-Diagnosis System
"""
from typing import Dict, List, Tuple
import re
from datetime import datetime


class RiskScoreCalculator:
    """Calculate risk score based on symptoms and patient data"""
    
    # High-risk symptoms (emergency)
    EMERGENCY_SYMPTOMS = [
        "chest pain", "đau ngực", "severe chest pain",
        "difficulty breathing", "khó thở", "shortness of breath",
        "coughing blood", "ho ra máu", "hemoptysis",
        "severe headache", "đau đầu dữ dội",
        "loss of consciousness", "bất tỉnh", "ngất xỉu",
        "severe abdominal pain", "đau bụng dữ dội",
        "stroke symptoms", "đột quỵ",
        "seizure", "co giật",
        "severe bleeding", "chảy máu nhiều"
    ]
    
    # Moderate risk symptoms
    HIGH_PRIORITY_SYMPTOMS = [
        "fever", "sốt", "high fever", "sốt cao",
        "persistent vomiting", "nôn liên tục",
        "severe diarrhea", "tiêu chảy nặng",
        "severe pain", "đau nhiều",
        "unable to walk", "không đi lại được",
        "confusion", "lú lẫn",
        "rapid heartbeat", "tim đập nhanh"
    ]
    
    # Department mapping
    DEPARTMENT_MAPPING = {
        "respiratory": {
            "keywords": ["cough", "breathing", "chest", "lung", "ho", "khó thở", "đau ngực"],
            "name": "Respiratory Medicine",
            "code": "RESP"
        },
        "cardiology": {
            "keywords": ["heart", "chest pain", "palpitation", "tim", "đau ngực trái"],
            "name": "Cardiology",
            "code": "CARD"
        },
        "gastroenterology": {
            "keywords": ["stomach", "abdominal", "diarrhea", "vomiting", "bụng", "tiêu chảy", "nôn"],
            "name": "Gastroenterology",
            "code": "GAST"
        },
        "neurology": {
            "keywords": ["headache", "dizziness", "seizure", "đau đầu", "chóng mặt"],
            "name": "Neurology",
            "code": "NEUR"
        },
        "orthopedics": {
            "keywords": ["bone", "joint", "fracture", "xương", "khớp", "gãy"],
            "name": "Orthopedics",
            "code": "ORTH"
        },
        "general": {
            "keywords": ["fever", "cold", "flu", "sốt", "cảm"],
            "name": "General Medicine",
            "code": "GENM"
        }
    }
    
    def __init__(self):
        self.base_risk = 30.0  # Base risk score
    
    def calculate_risk_score(
        self,
        symptoms: List[str],
        chief_complaint: str,
        age: int,
        vital_signs: Dict,
        medical_history: Dict
    ) -> Tuple[float, str, Dict]:
        """
        Calculate comprehensive risk score
        
        Args:
            symptoms: List of symptoms
            chief_complaint: Main complaint
            age: Patient age
            vital_signs: Temperature, BP, HR, etc.
            medical_history: Chronic diseases, allergies
            
        Returns:
            (risk_score, risk_category, details)
        """
        risk_score = self.base_risk
        risk_factors = []
        red_flags = []
        
        # 1. Symptom Analysis (40 points)
        symptom_risk, symptom_flags = self._analyze_symptoms(symptoms, chief_complaint)
        risk_score += symptom_risk
        red_flags.extend(symptom_flags)
        
        # 2. Age Factor (10 points)
        age_risk = self._calculate_age_risk(age)
        risk_score += age_risk
        if age_risk > 5:
            risk_factors.append(f"High-risk age group: {age} years")
        
        # 3. Vital Signs (25 points)
        vital_risk, vital_flags = self._analyze_vital_signs(vital_signs)
        risk_score += vital_risk
        red_flags.extend(vital_flags)
        
        # 4. Medical History (15 points)
        history_risk = self._analyze_medical_history(medical_history, symptoms)
        risk_score += history_risk
        
        # Cap at 100
        risk_score = min(risk_score, 100.0)
        
        # Determine category
        if risk_score >= 80:
            risk_category = "EMERGENCY"
        elif risk_score >= 60:
            risk_category = "HIGH"
        else:
            risk_category = "NORMAL"
        
        details = {
            "symptom_risk": symptom_risk,
            "age_risk": age_risk,
            "vital_risk": vital_risk,
            "history_risk": history_risk,
            "red_flags": red_flags,
            "risk_factors": risk_factors
        }
        
        return risk_score, risk_category, details
    
    def _analyze_symptoms(self, symptoms: List[str], chief_complaint: str) -> Tuple[float, List[str]]:
        """Analyze symptoms for risk"""
        risk = 0.0
        flags = []
        
        all_text = " ".join(symptoms + [chief_complaint]).lower()
        
        # Check for emergency symptoms
        for emergency in self.EMERGENCY_SYMPTOMS:
            if emergency.lower() in all_text:
                risk += 40.0
                flags.append(f"Emergency symptom detected: {emergency}")
                return (40.0, flags)  # Max out immediately
        
        # Check for high priority symptoms
        for high_priority in self.HIGH_PRIORITY_SYMPTOMS:
            if high_priority.lower() in all_text:
                risk += 20.0
                flags.append(f"High priority symptom: {high_priority}")
        
        return (min(risk, 40.0), flags)
    
    def _calculate_age_risk(self, age: int) -> float:
        """Calculate risk based on age"""
        if age < 5:
            return 10.0  # Infants and young children
        elif age > 70:
            return 8.0   # Elderly
        elif age > 60:
            return 5.0   # Senior
        elif age < 1:
            return 15.0  # Newborns
        else:
            return 0.0
    
    def _analyze_vital_signs(self, vital_signs: Dict) -> Tuple[float, List[str]]:
        """Analyze vital signs"""
        risk = 0.0
        flags = []
        
        # Temperature
        temp = vital_signs.get("temperature")
        if temp:
            if temp >= 39.5:
                risk += 10.0
                flags.append(f"High fever: {temp}°C")
            elif temp >= 38.5:
                risk += 5.0
            elif temp <= 35.5:
                risk += 8.0
                flags.append(f"Hypothermia: {temp}°C")
        
        # Blood Pressure
        bp_sys = vital_signs.get("blood_pressure_systolic")
        bp_dia = vital_signs.get("blood_pressure_diastolic")
        if bp_sys:
            if bp_sys >= 180 or bp_sys <= 90:
                risk += 10.0
                flags.append(f"Critical blood pressure: {bp_sys}/{bp_dia}")
            elif bp_sys >= 140 or bp_sys <= 100:
                risk += 5.0
        
        # Heart Rate
        hr = vital_signs.get("heart_rate")
        if hr:
            if hr >= 120 or hr <= 50:
                risk += 8.0
                flags.append(f"Abnormal heart rate: {hr} bpm")
            elif hr >= 100 or hr <= 60:
                risk += 3.0
        
        # Oxygen Saturation
        spo2 = vital_signs.get("oxygen_saturation")
        if spo2:
            if spo2 <= 90:
                risk += 15.0
                flags.append(f"Low oxygen: {spo2}%")
            elif spo2 <= 94:
                risk += 8.0
        
        return (min(risk, 25.0), flags)
    
    def _analyze_medical_history(self, history: Dict, symptoms: List[str]) -> float:
        """Analyze medical history"""
        risk = 0.0
        
        chronic_diseases = history.get("chronic_diseases", "").lower()
        
        # High-risk conditions
        high_risk_conditions = ["diabetes", "heart disease", "cancer", "kidney", "liver"]
        for condition in high_risk_conditions:
            if condition in chronic_diseases:
                risk += 5.0
        
        return min(risk, 15.0)
    
    def suggest_department(self, symptoms: List[str], chief_complaint: str) -> Tuple[str, str]:
        """
        Suggest appropriate department
        
        Returns:
            (department_name, department_code)
        """
        all_text = " ".join(symptoms + [chief_complaint]).lower()
        
        # Score each department
        scores = {}
        for dept_key, dept_info in self.DEPARTMENT_MAPPING.items():
            score = sum(1 for keyword in dept_info["keywords"] if keyword in all_text)
            scores[dept_key] = score
        
        # Get department with highest score
        if scores:
            best_dept = max(scores, key=scores.get)
            if scores[best_dept] > 0:
                dept_info = self.DEPARTMENT_MAPPING[best_dept]
                return (dept_info["name"], dept_info["code"])
        
        # Default to general medicine
        return ("General Medicine", "GENM")
    
    def generate_ai_reasoning(self, risk_score: float, details: Dict) -> str:
        """Generate human-readable reasoning"""
        reasoning = []
        
        if details["red_flags"]:
            reasoning.append("⚠️ Red flags detected:")
            for flag in details["red_flags"]:
                reasoning.append(f"  • {flag}")
        
        if risk_score >= 80:
            reasoning.append("🚨 EMERGENCY: Immediate medical attention required")
        elif risk_score >= 60:
            reasoning.append("⚡ HIGH PRIORITY: Should be seen within 15 minutes")
        else:
            reasoning.append("✓ NORMAL: Standard queue")
        
        reasoning.append(f"\nRisk Score Breakdown:")
        reasoning.append(f"  • Symptoms: +{details['symptom_risk']:.1f}")
        reasoning.append(f"  • Age factor: +{details['age_risk']:.1f}")
        reasoning.append(f"  • Vital signs: +{details['vital_risk']:.1f}")
        reasoning.append(f"  • Medical history: +{details['history_risk']:.1f}")
        
        return "\n".join(reasoning)


# Singleton instance
risk_calculator = RiskScoreCalculator()
