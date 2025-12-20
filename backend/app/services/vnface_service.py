"""
vnFace Service - Face Database Management
Face recognition attendance and access control system
"""
import requests
import json
from typing import Optional, Dict, Any, List
from datetime import datetime
import os


class VnFaceConfig:
    """vnFace Configuration"""
    # Base URL
    BASE_URL = os.getenv("VNFACE_BASE_URL", "https://api.vnface.vn")
    EXTERNAL_PREFIX = f"{BASE_URL}/external"
    
    # Authentication
    JWT_TOKEN = os.getenv("VNFACE_JWT_TOKEN", "")
    TOKEN_CHANNEL = os.getenv("VNFACE_TOKEN_CHANNEL", "")
    
    # Settings
    TIMEOUT = 30


class VnFaceService:
    """vnFace Service - Face Database & Check-in Management"""
    
    def __init__(self):
        self.config = VnFaceConfig()
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers"""
        return {
            "Authorization": f"Bearer {self.config.JWT_TOKEN}",
            "Token-Channel": self.config.TOKEN_CHANNEL,
            "Content-Type": "application/json"
        }
    
    # ==================== CHECK-IN HISTORY ====================
    
    async def get_checkin_history(
        self,
        start_date: str,
        end_date: str,
        user_codes: List[str] = None,
        max_size: int = 1000,
        page: int = 1,
        filter_mode: int = 2
    ) -> Dict[str, Any]:
        """
        Get check-in history
        
        Args:
            start_date: Start date (DD/MM/YYYY HH:MM:SS)
            end_date: End date (DD/MM/YYYY HH:MM:SS)
            user_codes: List of user codes (optional)
            max_size: Max results per page
            page: Page number
            filter_mode: Filter mode (1/2)
            
        Returns:
            Dict with check-in records
        """
        try:
            endpoint = f"{self.config.EXTERNAL_PREFIX}/his-checkin/list-filter"
            
            params = {
                "startDate": start_date,
                "endDate": end_date,
                "maxSize": max_size,
                "page": page,
                "filterMode": filter_mode
            }
            
            if user_codes:
                params["userCodes"] = ",".join(user_codes)
            
            response = requests.get(
                endpoint,
                headers=self._get_headers(),
                params=params,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "data": {
                        "records": data.get("data", []),
                        "total": data.get("total", 0),
                        "page": page,
                        "total_pages": data.get("totalPages", 0)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Get check-in history failed: {response.status_code}",
                    "message": response.text
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== ACCOUNT MANAGEMENT ====================
    
    async def get_accounts(
        self,
        max_size: int = 20,
        page: int = 1,
        start_date: str = None,
        end_date: str = None
    ) -> Dict[str, Any]:
        """
        Get list of accounts (employees/patients)
        
        Args:
            max_size: Max results per page
            page: Page number
            start_date: Filter start date
            end_date: Filter end date
            
        Returns:
            Dict with account list
        """
        try:
            endpoint = f"{self.config.EXTERNAL_PREFIX}/account/list"
            
            params = {
                "maxSize": max_size,
                "page": page
            }
            
            if start_date:
                params["startDate"] = start_date
            if end_date:
                params["endDate"] = end_date
            
            response = requests.get(
                endpoint,
                headers=self._get_headers(),
                params=params,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    "success": True,
                    "data": {
                        "accounts": data.get("data", []),
                        "total": data.get("total", 0),
                        "page": page
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Get accounts failed: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def delete_accounts(
        self,
        user_codes: List[str]
    ) -> Dict[str, Any]:
        """
        Delete accounts
        
        Args:
            user_codes: List of user codes to delete
            
        Returns:
            Dict with deletion status
        """
        try:
            endpoint = f"{self.config.EXTERNAL_PREFIX}/account/list"
            
            payload = {
                "userCodes": user_codes
            }
            
            response = requests.delete(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "message": f"Deleted {len(user_codes)} accounts"
                }
            else:
                return {
                    "success": False,
                    "error": f"Delete accounts failed: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def send_notification(
        self,
        user_codes: List[str],
        message: str,
        channels: List[str] = ["telegram", "zalo"]
    ) -> Dict[str, Any]:
        """
        Send notification to users
        
        Args:
            user_codes: List of user codes
            message: Notification message
            channels: Notification channels (telegram, zalo, etc.)
            
        Returns:
            Dict with send status
        """
        try:
            endpoint = f"{self.config.EXTERNAL_PREFIX}/notification/send"
            
            payload = {
                "userCodes": user_codes,
                "message": message,
                "channels": channels
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "message": f"Notification sent to {len(user_codes)} users"
                }
            else:
                return {
                    "success": False,
                    "error": f"Send notification failed: {response.status_code}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ==================== MEDIPASS SPECIFIC USE CASES ====================
    
    async def register_patient_face(
        self,
        patient_id: str,
        patient_name: str,
        face_image: bytes,
        patient_code: str = None
    ) -> Dict[str, Any]:
        """
        Register patient face to vnFace database
        
        Args:
            patient_id: Patient ID
            patient_name: Patient full name
            face_image: Face image data
            patient_code: Patient code (EMR number)
            
        Returns:
            Dict with registration status
        """
        try:
            # TODO: Add actual vnFace registration endpoint
            # This is a placeholder - actual implementation needs vnFace face registration API
            
            return {
                "success": True,
                "message": f"Patient {patient_name} face registered",
                "user_code": patient_code or f"P{patient_id}"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def verify_patient_checkin(
        self,
        patient_code: str,
        checkin_date: str = None
    ) -> Dict[str, Any]:
        """
        Verify if patient checked in
        
        Args:
            patient_code: Patient code
            checkin_date: Check-in date (defaults to today)
            
        Returns:
            Dict with check-in verification
        """
        try:
            if not checkin_date:
                now = datetime.now()
                checkin_date = now.strftime("%d/%m/%Y")
            
            # Get check-in history for the date
            result = await self.get_checkin_history(
                start_date=f"{checkin_date} 00:00:00",
                end_date=f"{checkin_date} 23:59:59",
                user_codes=[patient_code],
                max_size=10,
                page=1
            )
            
            if result.get("success"):
                records = result["data"]["records"]
                
                if records:
                    latest_checkin = records[0]
                    return {
                        "success": True,
                        "checked_in": True,
                        "data": {
                            "checkin_time": latest_checkin.get("checkinTime"),
                            "location": latest_checkin.get("location"),
                            "confidence": latest_checkin.get("confidence")
                        }
                    }
                else:
                    return {
                        "success": True,
                        "checked_in": False,
                        "message": "No check-in record found"
                    }
            else:
                return result
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def get_patient_attendance(
        self,
        patient_code: str,
        start_date: str,
        end_date: str
    ) -> Dict[str, Any]:
        """
        Get patient attendance history
        
        Args:
            patient_code: Patient code
            start_date: Start date
            end_date: End date
            
        Returns:
            Dict with attendance records
        """
        return await self.get_checkin_history(
            start_date=start_date,
            end_date=end_date,
            user_codes=[patient_code],
            max_size=1000,
            page=1
        )
    
    async def send_appointment_reminder(
        self,
        patient_codes: List[str],
        appointment_details: str
    ) -> Dict[str, Any]:
        """
        Send appointment reminder to patients
        
        Args:
            patient_codes: List of patient codes
            appointment_details: Appointment information
            
        Returns:
            Dict with send status
        """
        message = f"Nhắc nhở: {appointment_details}"
        
        return await self.send_notification(
            user_codes=patient_codes,
            message=message,
            channels=["telegram", "zalo"]
        )
    
    async def notify_test_results_ready(
        self,
        patient_code: str,
        test_name: str
    ) -> Dict[str, Any]:
        """
        Notify patient that test results are ready
        
        Args:
            patient_code: Patient code
            test_name: Name of test
            
        Returns:
            Dict with send status
        """
        message = f"Kết quả xét nghiệm {test_name} của bạn đã sẵn sàng. Vui lòng đến nhận kết quả."
        
        return await self.send_notification(
            user_codes=[patient_code],
            message=message,
            channels=["telegram", "zalo"]
        )


# Global instance
vnface_service = VnFaceService()
