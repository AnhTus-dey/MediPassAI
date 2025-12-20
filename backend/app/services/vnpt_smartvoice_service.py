"""
VNPT SmartVoice Service - Text to Speech & Speech to Text
Based on VNPT SmartVoice API Documentation
"""
import requests
import json
import base64
from typing import Optional, Dict, Any, List
from datetime import datetime
import os


class VNPTSmartVoiceConfig:
    """VNPT SmartVoice Configuration"""
    # Base URLs
    BASE_URL = os.getenv("VNPT_SMARTVOICE_BASE_URL", "https://api.smartvoice.vnpt.vn")
    TTS_URL = f"{BASE_URL}/tts-service"
    STT_URL = f"{BASE_URL}/stt-service"
    EVAL_URL = f"{BASE_URL}/eval-emotion-service"
    
    # Credentials
    TOKEN_ID = os.getenv("VNPT_TOKEN_ID", "")
    TOKEN_KEY = os.getenv("VNPT_TOKEN_KEY", "")
    AUTHORIZATION = os.getenv("VNPT_AUTHORIZATION", "")
    
    # Default settings
    TIMEOUT = 60


class VNPTSmartVoiceService:
    """VNPT SmartVoice Service - TTS & STT"""
    
    def __init__(self):
        self.config = VNPTSmartVoiceConfig()
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers"""
        return {
            "Authorization": self.config.AUTHORIZATION,
            "Token-id": self.config.TOKEN_ID,
            "Token-key": self.config.TOKEN_KEY,
            "Content-Type": "application/json"
        }
    
    # ==================== TEXT TO SPEECH ====================
    
    async def text_to_speech(
        self,
        text: str,
        voice: str = "leminh",
        speed: float = 1.0,
        audio_type: str = "wav"
    ) -> Dict[str, Any]:
        """
        Convert text to speech
        
        Args:
            text: Text to convert
            voice: Voice name (leminh, myan, linhsan, etc.)
            speed: Speech speed (0.5 - 2.0)
            audio_type: Output format (wav, mp3)
            
        Returns:
            Dict with audio data or URL
        """
        try:
            endpoint = f"{self.config.TTS_URL}/v1/standard"
            
            payload = {
                "text": text,
                "voice": voice,
                "speed": speed,
                "audio_type": audio_type
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "data": {
                        "audio_url": data.get("audio_url"),
                        "audio_base64": data.get("audio_data"),
                        "duration": data.get("duration"),
                        "format": audio_type,
                        "voice": voice
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"TTS failed: {response.status_code}",
                    "message": response.text
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def text_to_speech_grpc(
        self,
        text: str,
        voice: str = "leminh",
        speed: float = 1.0,
        audio_type: str = "wav"
    ) -> Dict[str, Any]:
        """
        Convert text to speech using gRPC (faster)
        
        Args:
            text: Text to convert
            voice: Voice name
            speed: Speech speed
            audio_type: Output format
            
        Returns:
            Dict with audio data
        """
        try:
            endpoint = f"{self.config.TTS_URL}/v2/grpc"
            
            payload = {
                "text": text,
                "voice": voice,
                "speed": speed,
                "audio_type": audio_type
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "data": {
                        "audio_base64": data.get("audio_data"),
                        "duration": data.get("duration"),
                        "format": audio_type
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"TTS gRPC failed: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def check_tts_status(self, request_id: str) -> Dict[str, Any]:
        """
        Check TTS processing status
        
        Args:
            request_id: Request ID from async TTS
            
        Returns:
            Dict with status
        """
        try:
            endpoint = f"{self.config.TTS_URL}/v1/check-status"
            
            payload = {
                "request_id": request_id
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "status": data.get("status"),
                    "audio_url": data.get("audio_url"),
                    "progress": data.get("progress", 0)
                }
            else:
                return {
                    "success": False,
                    "error": f"Status check failed: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== SPEECH TO TEXT ====================
    
    async def speech_to_text(
        self,
        audio_data: bytes,
        audio_format: str = "wav",
        language: str = "vi-VN",
        sample_rate: int = 16000
    ) -> Dict[str, Any]:
        """
        Convert speech to text
        
        Args:
            audio_data: Audio file data
            audio_format: Audio format (wav, mp3, flac)
            language: Language code (vi-VN)
            sample_rate: Audio sample rate (8000, 16000)
            
        Returns:
            Dict with transcribed text
        """
        try:
            endpoint = f"{self.config.STT_URL}/v1/grpc/standard"
            
            # Convert audio to base64
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            payload = {
                "audio_data": audio_base64,
                "audio_format": audio_format,
                "language": language,
                "sample_rate": sample_rate
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "data": {
                        "text": data.get("text", ""),
                        "confidence": data.get("confidence", 0),
                        "words": data.get("words", []),
                        "duration": data.get("duration", 0)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"STT failed: {response.status_code}",
                    "message": response.text
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def speech_to_text_async(
        self,
        audio_data: bytes,
        audio_format: str = "wav",
        language: str = "vi-VN"
    ) -> Dict[str, Any]:
        """
        Convert speech to text asynchronously (for long audio)
        
        Args:
            audio_data: Audio file data
            audio_format: Audio format
            language: Language code
            
        Returns:
            Dict with session_id for polling
        """
        try:
            endpoint = f"{self.config.STT_URL}/v1/grpc/async/standard"
            
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            payload = {
                "audio_data": audio_base64,
                "audio_format": audio_format,
                "language": language
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "session_id": data.get("session_id"),
                    "status": "processing"
                }
            else:
                return {
                    "success": False,
                    "error": f"Async STT failed: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== CONVERSATION ANALYSIS ====================
    
    async def summarize_conversation(
        self,
        transcript: str,
        timeline: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Summarize conversation with timeline
        
        Args:
            transcript: Full conversation transcript
            timeline: List of conversation segments with timestamps
            
        Returns:
            Dict with summary
        """
        try:
            endpoint = f"{self.config.EVAL_URL}/v1/conversation/summary"
            
            payload = {
                "transcript": transcript,
                "timeline": timeline or []
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "data": {
                        "summary": data.get("summary", ""),
                        "key_points": data.get("key_points", []),
                        "sentiment": data.get("sentiment", "neutral"),
                        "topics": data.get("topics", [])
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Summary failed: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def summarize_meeting(
        self,
        transcript: str,
        participants: List[str] = None
    ) -> Dict[str, Any]:
        """
        Summarize meeting conversation
        
        Args:
            transcript: Meeting transcript
            participants: List of participant names
            
        Returns:
            Dict with meeting summary
        """
        try:
            endpoint = f"{self.config.EVAL_URL}/v1/conversation/summary-meeting"
            
            payload = {
                "transcript": transcript,
                "participants": participants or []
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "data": {
                        "summary": data.get("summary", ""),
                        "agenda": data.get("agenda", []),
                        "action_items": data.get("action_items", []),
                        "decisions": data.get("decisions", []),
                        "next_steps": data.get("next_steps", [])
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Meeting summary failed: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== MEDIPASS SPECIFIC USE CASES ====================
    
    async def voice_consultation(
        self,
        audio_data: bytes,
        patient_id: str
    ) -> Dict[str, Any]:
        """
        Voice-based medical consultation
        
        Args:
            audio_data: Patient's voice recording
            patient_id: Patient identifier
            
        Returns:
            Dict with transcribed text and AI response
        """
        try:
            # Step 1: Speech to text
            stt_result = await self.speech_to_text(audio_data)
            
            if not stt_result.get("success"):
                return stt_result
            
            text = stt_result["data"]["text"]
            
            # Step 2: Get AI response (would integrate with SmartBot here)
            # ai_response = await vnpt_smartbot_service.ask_question(patient_id, text)
            
            return {
                "success": True,
                "data": {
                    "transcribed_text": text,
                    "confidence": stt_result["data"]["confidence"],
                    # "ai_response": ai_response["data"]["responses"]
                }
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def read_prescription(
        self,
        prescription_text: str,
        voice: str = "linhsan",
        language: str = "vi"
    ) -> Dict[str, Any]:
        """
        Read prescription aloud for patient
        
        Args:
            prescription_text: Prescription instructions
            voice: Voice to use
            language: Language
            
        Returns:
            Dict with audio data
        """
        return await self.text_to_speech(
            text=prescription_text,
            voice=voice,
            speed=0.9  # Slightly slower for medical instructions
        )
    
    async def accessibility_announcement(
        self,
        message: str,
        priority: str = "normal"
    ) -> Dict[str, Any]:
        """
        Accessibility feature for visually impaired patients
        
        Args:
            message: Message to announce
            priority: Priority level (normal/urgent)
            
        Returns:
            Dict with audio data
        """
        speed = 1.0 if priority == "normal" else 1.2
        
        return await self.text_to_speech(
            text=message,
            voice="leminh",
            speed=speed
        )
    
    async def transcribe_consultation(
        self,
        audio_file: bytes,
        doctor_id: str,
        patient_id: str
    ) -> Dict[str, Any]:
        """
        Transcribe doctor-patient consultation
        
        Args:
            audio_file: Consultation recording
            doctor_id: Doctor identifier
            patient_id: Patient identifier
            
        Returns:
            Dict with transcript and summary
        """
        try:
            # Step 1: Transcribe
            stt_result = await self.speech_to_text(audio_file)
            
            if not stt_result.get("success"):
                return stt_result
            
            transcript = stt_result["data"]["text"]
            
            # Step 2: Summarize
            summary_result = await self.summarize_conversation(transcript)
            
            return {
                "success": True,
                "data": {
                    "transcript": transcript,
                    "summary": summary_result.get("data", {}).get("summary", ""),
                    "key_points": summary_result.get("data", {}).get("key_points", []),
                    "confidence": stt_result["data"]["confidence"]
                }
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}


# Global instance
vnpt_smartvoice_service = VNPTSmartVoiceService()
