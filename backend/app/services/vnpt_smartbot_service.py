"""
VNPT SmartBot Service - Medical AI Chatbot Integration
Based on VNPT SmartBot API Documentation
"""
import requests
import json
import base64
from typing import Optional, Dict, Any, List
from datetime import datetime
import os


class VNPTSmartBotConfig:
    """VNPT SmartBot Configuration"""
    # Base URL
    BASE_URL = "https://assistant-stream.vnpt.vn/v1"
    CONVERSATION_URL = f"{BASE_URL}/conversation"
    
    # Credentials (from environment)
    ACCESS_TOKEN = os.getenv("VNPT_SMARTBOT_TOKEN", "")
    TOKEN_ID = os.getenv("VNPT_TOKEN_ID", "")
    TOKEN_KEY = os.getenv("VNPT_TOKEN_KEY", "")
    BOT_ID = os.getenv("VNPT_SMARTBOT_BOT_ID", "")
    
    # Default settings
    INPUT_CHANNEL = "livechat"
    TIMEOUT = 30


class VNPTSmartBotService:
    """VNPT SmartBot Service - Medical AI Chatbot"""
    
    def __init__(self):
        self.config = VNPTSmartBotConfig()
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers"""
        return {
            "Authorization": f"Bearer {self.config.ACCESS_TOKEN}",
            "Token-id": self.config.TOKEN_ID,
            "Token-key": self.config.TOKEN_KEY,
            "Content-Type": "application/json"
        }
    
    async def send_message(
        self,
        text: str,
        sender_id: str,
        session_id: str = None,
        metadata: Dict[str, Any] = None,
        audio_data: str = None
    ) -> Dict[str, Any]:
        """
        Send message to SmartBot and get response
        
        Args:
            text: User's text message
            sender_id: Unique sender identifier (patient_id)
            session_id: Conversation session ID
            metadata: Additional metadata (variables to pass to bot)
            audio_data: Base64 encoded audio (for voice input)
            
        Returns:
            Dict with bot response
        """
        try:
            # Generate session_id if not provided
            if not session_id:
                session_id = f"session_{sender_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            # Prepare metadata
            bot_metadata = {"button_variables": []}
            if metadata:
                for key, value in metadata.items():
                    bot_metadata["button_variables"].append({
                        "variableName": key,
                        "value": str(value)
                    })
            
            # Prepare payload
            payload = {
                "bot_id": self.config.BOT_ID,
                "sender_id": sender_id,
                "text": text,
                "input_channel": self.config.INPUT_CHANNEL,
                "session_id": session_id,
                "metadata": bot_metadata
            }
            
            # Add audio if provided
            if audio_data:
                payload["audio"] = audio_data
            
            response = requests.post(
                self.config.CONVERSATION_URL,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Parse response
                return self._parse_response(data, session_id)
            else:
                return {
                    "success": False,
                    "error": f"SmartBot API error: {response.status_code}",
                    "message": response.text
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _parse_response(self, data: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """
        Parse SmartBot response
        
        Args:
            data: Raw response from SmartBot
            session_id: Current session ID
            
        Returns:
            Parsed response
        """
        try:
            # Decode base64 data if present
            if "dataBase64" in data:
                decoded = base64.b64decode(data["dataBase64"]).decode('utf-8')
                decoded_data = json.loads(decoded)
                
                sb_data = decoded_data.get("object", {}).get("sb", {})
                card_data = sb_data.get("card_data", [])
                
                # Extract responses
                responses = []
                has_transfer = False
                
                for card in card_data:
                    card_type = card.get("type")
                    
                    if card_type == "text":
                        responses.append({
                            "type": "text",
                            "text": card.get("text", ""),
                            "play_type": card.get("play_type", "text"),
                            "audio_url": card.get("audio_url", ""),
                            "buttons": card.get("buttons", [])
                        })
                    
                    elif card_type == "chuyen_gdv":
                        # Transfer to human agent
                        has_transfer = True
                        responses.append({
                            "type": "transfer",
                            "message": "Chuyển sang giao dịch viên"
                        })
                
                return {
                    "success": True,
                    "session_id": session_id,
                    "data": {
                        "responses": responses,
                        "has_transfer": has_transfer,
                        "intent": sb_data.get("intent_name", ""),
                        "fee": decoded_data.get("object", {}).get("fee", {}),
                        "raw_data": card_data
                    }
                }
            else:
                return {
                    "success": True,
                    "session_id": session_id,
                    "data": {
                        "responses": [{"type": "text", "text": data.get("message", "")}],
                        "has_transfer": False,
                        "raw_data": data
                    }
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to parse response: {str(e)}",
                "raw_data": data
            }
    
    async def medical_consultation(
        self,
        patient_id: str,
        symptoms: List[str],
        patient_info: Dict[str, Any],
        session_id: str = None
    ) -> Dict[str, Any]:
        """
        Medical consultation using SmartBot
        
        Args:
            patient_id: Patient identifier
            symptoms: List of symptoms
            patient_info: Patient information (age, gender, etc.)
            session_id: Conversation session ID
            
        Returns:
            Bot's medical consultation response
        """
        # Prepare message
        symptoms_text = ", ".join(symptoms)
        message = f"Tôi đang có các triệu chứng: {symptoms_text}. Xin tư vấn."
        
        # Prepare metadata with patient info
        metadata = {
            "patient_age": patient_info.get("age", ""),
            "patient_gender": patient_info.get("gender", ""),
            "patient_name": patient_info.get("name", ""),
            "symptoms": symptoms_text
        }
        
        return await self.send_message(
            text=message,
            sender_id=patient_id,
            session_id=session_id,
            metadata=metadata
        )
    
    async def ask_question(
        self,
        patient_id: str,
        question: str,
        context: Dict[str, Any] = None,
        session_id: str = None
    ) -> Dict[str, Any]:
        """
        Ask a general medical question
        
        Args:
            patient_id: Patient identifier
            question: Medical question
            context: Additional context
            session_id: Conversation session ID
            
        Returns:
            Bot's answer
        """
        metadata = context or {}
        
        return await self.send_message(
            text=question,
            sender_id=patient_id,
            session_id=session_id,
            metadata=metadata
        )
    
    async def check_symptoms(
        self,
        patient_id: str,
        symptoms: List[str],
        duration: str = None,
        severity: str = None,
        session_id: str = None
    ) -> Dict[str, Any]:
        """
        Check symptoms and get recommendations
        
        Args:
            patient_id: Patient identifier
            symptoms: List of symptoms
            duration: How long symptoms have lasted
            severity: Symptom severity (mild/moderate/severe)
            session_id: Conversation session ID
            
        Returns:
            Symptom analysis and recommendations
        """
        # Build detailed symptom message
        symptoms_list = ", ".join(symptoms)
        message = f"Tôi bị {symptoms_list}"
        
        if duration:
            message += f", kéo dài {duration}"
        
        if severity:
            severity_vn = {
                "mild": "nhẹ",
                "moderate": "vừa phải",
                "severe": "nghiêm trọng"
            }.get(severity, severity)
            message += f", mức độ {severity_vn}"
        
        message += ". Tôi nên làm gì?"
        
        metadata = {
            "symptoms": symptoms_list,
            "duration": duration or "",
            "severity": severity or ""
        }
        
        return await self.send_message(
            text=message,
            sender_id=patient_id,
            session_id=session_id,
            metadata=metadata
        )
    
    async def medication_query(
        self,
        patient_id: str,
        medication_name: str,
        query_type: str = "usage",
        session_id: str = None
    ) -> Dict[str, Any]:
        """
        Query about medication
        
        Args:
            patient_id: Patient identifier
            medication_name: Name of medication
            query_type: Type of query (usage/side_effects/interactions/dosage)
            session_id: Conversation session ID
            
        Returns:
            Medication information
        """
        query_templates = {
            "usage": f"Thuốc {medication_name} dùng để làm gì?",
            "side_effects": f"Thuốc {medication_name} có tác dụng phụ gì?",
            "interactions": f"Thuốc {medication_name} tương tác với thuốc nào?",
            "dosage": f"Liều lượng thuốc {medication_name} như thế nào?"
        }
        
        message = query_templates.get(query_type, f"Cho tôi biết về thuốc {medication_name}")
        
        metadata = {
            "medication_name": medication_name,
            "query_type": query_type
        }
        
        return await self.send_message(
            text=message,
            sender_id=patient_id,
            session_id=session_id,
            metadata=metadata
        )
    
    async def appointment_booking(
        self,
        patient_id: str,
        department: str = None,
        doctor: str = None,
        preferred_date: str = None,
        session_id: str = None
    ) -> Dict[str, Any]:
        """
        Help with appointment booking
        
        Args:
            patient_id: Patient identifier
            department: Department name
            doctor: Doctor name
            preferred_date: Preferred date
            session_id: Conversation session ID
            
        Returns:
            Appointment booking assistance
        """
        message = "Tôi muốn đặt lịch khám"
        
        if department:
            message += f" tại khoa {department}"
        if doctor:
            message += f" với bác sĩ {doctor}"
        if preferred_date:
            message += f" vào ngày {preferred_date}"
        
        metadata = {
            "department": department or "",
            "doctor": doctor or "",
            "preferred_date": preferred_date or ""
        }
        
        return await self.send_message(
            text=message,
            sender_id=patient_id,
            session_id=session_id,
            metadata=metadata
        )
    
    async def health_education(
        self,
        patient_id: str,
        topic: str,
        session_id: str = None
    ) -> Dict[str, Any]:
        """
        Get health education information
        
        Args:
            patient_id: Patient identifier
            topic: Health topic
            session_id: Conversation session ID
            
        Returns:
            Educational content
        """
        message = f"Cho tôi biết về {topic}"
        
        metadata = {
            "topic": topic,
            "query_type": "health_education"
        }
        
        return await self.send_message(
            text=message,
            sender_id=patient_id,
            session_id=session_id,
            metadata=metadata
        )


# Global instance
vnpt_smartbot_service = VNPTSmartBotService()
