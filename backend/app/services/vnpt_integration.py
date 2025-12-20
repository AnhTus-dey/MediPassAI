"""
VNPT API Integration Service
Complete integration with VNPT services
"""
import requests
import json
from typing import Optional, Dict, Any
from datetime import datetime
import base64


class VNPTConfig:
    """VNPT API Configuration"""
    # Base URLs (Update with actual VNPT endpoints)
    EKYC_BASE_URL = "https://api.vnpt.vn/ekyc/v1"
    AI_BASE_URL = "https://api.vnpt.vn/ai/v1"
    SMS_BASE_URL = "https://api.vnpt.vn/sms/v1"
    ZALO_BASE_URL = "https://api.vnpt.vn/zalo/v1"
    
    # API Keys (Load from environment)
    API_KEY = "your-vnpt-api-key"
    SECRET_KEY = "your-vnpt-secret-key"
    
    # Timeouts
    TIMEOUT = 30


class VNPTeKYCService:
    """VNPT eKYC Service Integration"""
    
    def __init__(self):
        self.base_url = VNPTConfig.EKYC_BASE_URL
        self.api_key = VNPTConfig.API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def verify_cccd(self, front_image: str, back_image: str) -> Dict[str, Any]:
        """
        Verify CCCD (Citizen ID Card) using VNPT OCR
        
        Args:
            front_image: Base64 encoded front image
            back_image: Base64 encoded back image
            
        Returns:
            Dict with extracted information
        """
        try:
            endpoint = f"{self.base_url}/cccd/ocr"
            
            payload = {
                "front_image": front_image,
                "back_image": back_image,
                "request_id": f"REQ_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            }
            
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=VNPTConfig.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "data": {
                        "id_number": data.get("id_number"),
                        "full_name": data.get("full_name"),
                        "date_of_birth": data.get("date_of_birth"),
                        "gender": data.get("gender"),
                        "nationality": data.get("nationality"),
                        "place_of_origin": data.get("place_of_origin"),
                        "place_of_residence": data.get("place_of_residence"),
                        "expiry_date": data.get("expiry_date"),
                        "confidence": data.get("confidence", 0)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"VNPT API error: {response.status_code}",
                    "message": response.text
                }
                
        except requests.exceptions.Timeout:
            return {"success": False, "error": "Request timeout"}
        except requests.exceptions.RequestException as e:
            return {"success": False, "error": f"Request failed: {str(e)}"}
        except Exception as e:
            return {"success": False, "error": f"Unexpected error: {str(e)}"}
    
    async def verify_face(self, face_image: str, id_card_face: str) -> Dict[str, Any]:
        """
        Verify face match using VNPT Face Recognition
        
        Args:
            face_image: Base64 encoded face photo
            id_card_face: Base64 encoded face from ID card
            
        Returns:
            Dict with matching result
        """
        try:
            endpoint = f"{self.base_url}/face/compare"
            
            payload = {
                "face_1": face_image,
                "face_2": id_card_face,
                "request_id": f"FACE_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            }
            
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=VNPTConfig.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "data": {
                        "is_match": data.get("is_match", False),
                        "similarity": data.get("similarity", 0),
                        "confidence": data.get("confidence", 0),
                        "threshold": data.get("threshold", 0.85)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"VNPT API error: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def ocr_insurance_card(self, image: str) -> Dict[str, Any]:
        """
        OCR Insurance Card (BHYT) using VNPT
        
        Args:
            image: Base64 encoded insurance card image
            
        Returns:
            Dict with extracted information
        """
        try:
            endpoint = f"{self.base_url}/insurance/ocr"
            
            payload = {
                "image": image,
                "request_id": f"INS_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            }
            
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=VNPTConfig.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "data": {
                        "insurance_number": data.get("insurance_number"),
                        "full_name": data.get("full_name"),
                        "date_of_birth": data.get("date_of_birth"),
                        "valid_from": data.get("valid_from"),
                        "valid_to": data.get("valid_to"),
                        "hospital_code": data.get("hospital_code"),
                        "confidence": data.get("confidence", 0)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"VNPT API error: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}


class VNPTAIService:
    """VNPT AI Service Integration"""
    
    def __init__(self):
        self.base_url = VNPTConfig.AI_BASE_URL
        self.api_key = VNPTConfig.API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def medical_diagnosis(self, symptoms: list, patient_data: dict) -> Dict[str, Any]:
        """
        Get AI medical diagnosis from VNPT
        
        Args:
            symptoms: List of symptoms
            patient_data: Patient information (age, gender, vitals, etc.)
            
        Returns:
            Dict with diagnosis and recommendations
        """
        try:
            endpoint = f"{self.base_url}/medical/diagnosis"
            
            payload = {
                "symptoms": symptoms,
                "patient_age": patient_data.get("age"),
                "patient_gender": patient_data.get("gender"),
                "vital_signs": patient_data.get("vital_signs"),
                "medical_history": patient_data.get("medical_history", []),
                "request_id": f"DIAG_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            }
            
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=VNPTConfig.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "data": {
                        "diagnosis": data.get("diagnosis"),
                        "confidence": data.get("confidence"),
                        "risk_level": data.get("risk_level"),
                        "recommended_department": data.get("recommended_department"),
                        "recommended_tests": data.get("recommended_tests", []),
                        "warnings": data.get("warnings", []),
                        "explanation": data.get("explanation")
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"VNPT API error: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def chatbot_query(self, question: str, context: dict = None) -> Dict[str, Any]:
        """
        Query VNPT Medical Chatbot
        
        Args:
            question: User's question
            context: Conversation context
            
        Returns:
            Dict with answer
        """
        try:
            endpoint = f"{self.base_url}/chatbot/query"
            
            payload = {
                "question": question,
                "context": context or {},
                "language": "vi",
                "request_id": f"CHAT_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            }
            
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=VNPTConfig.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "data": {
                        "answer": data.get("answer"),
                        "confidence": data.get("confidence"),
                        "follow_up_questions": data.get("follow_up_questions", [])
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"VNPT API error: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}


class VNPTNotificationService:
    """VNPT Notification Service (SMS, Zalo)"""
    
    def __init__(self):
        self.sms_base_url = VNPTConfig.SMS_BASE_URL
        self.zalo_base_url = VNPTConfig.ZALO_BASE_URL
        self.api_key = VNPTConfig.API_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def send_sms(self, phone: str, message: str) -> Dict[str, Any]:
        """
        Send SMS via VNPT
        
        Args:
            phone: Phone number
            message: SMS message
            
        Returns:
            Dict with send status
        """
        try:
            endpoint = f"{self.sms_base_url}/send"
            
            payload = {
                "phone": phone,
                "message": message,
                "sender": "MediPass",
                "request_id": f"SMS_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            }
            
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=VNPTConfig.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "data": {
                        "message_id": data.get("message_id"),
                        "status": data.get("status")
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"VNPT API error: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def send_zalo(self, zalo_id: str, template_id: str, params: dict) -> Dict[str, Any]:
        """
        Send Zalo notification via VNPT
        
        Args:
            zalo_id: Zalo user ID
            template_id: Zalo template ID
            params: Template parameters
            
        Returns:
            Dict with send status
        """
        try:
            endpoint = f"{self.zalo_base_url}/send"
            
            payload = {
                "recipient": zalo_id,
                "template_id": template_id,
                "params": params,
                "request_id": f"ZALO_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            }
            
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=VNPTConfig.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "data": {
                        "message_id": data.get("message_id"),
                        "status": data.get("status")
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"VNPT API error: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}


# Initialize services
vnpt_ekyc_service = VNPTeKYCService()
vnpt_ai_service = VNPTAIService()
vnpt_notification_service = VNPTNotificationService()
