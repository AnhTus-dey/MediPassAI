"""
VNPT eKYC Service - FIXED COMPLETE VERSION
Tuân thủ 100% tài liệu API chính thức
"""
import requests
import json
from typing import Optional, Dict, Any
from datetime import datetime
import os


class VNPTeKYCConfig:
    """VNPT eKYC Configuration"""
    BASE_URL = "https://api.idg.vnpt.vn"
    AUTH_URL = f"{BASE_URL}/auth/oauth/token"
    FILE_SERVICE_URL = f"{BASE_URL}/file-service/v1"
    AI_SERVICE_URL = f"{BASE_URL}/ai/v1"
    AI_WEB_SERVICE_URL = f"{BASE_URL}/ai/v1/web"
    
    # Credentials
    USERNAME = os.getenv("VNPT_USERNAME", "nat722003@gmail.com")
    PASSWORD = os.getenv("VNPT_PASSWORD", "zX^4y7Km")
    CLIENT_ID = "clientapp"
    CLIENT_SECRET = "password"
    GRANT_TYPE = "password"
    
    TOKEN_ID = os.getenv("VNPT_TOKEN_ID", "45fb2e05-921a-4c0c-e063-63199f0afcf4")
    TOKEN_KEY = os.getenv("VNPT_TOKEN_KEY", "MFwwDQYJKoZIhvcNAQEBBQADSwAwSAJBAMR2Yqz+8MxDQUMTjZVi0WioPnOq5FG2sTdqDeKQ58GIFa2ijA50epy8uiFEBwx4SXFm8vACmV2ziAp+UNMjdO8CAwEAAQ==")
    MAC_ADDRESS = "MEDIPASS-EKYC-001"
    
    TIMEOUT = 60


class VNPTeKYCService:
    """VNPT eKYC Service - Complete Implementation"""
    
    def __init__(self):
        self.config = VNPTeKYCConfig()
        self.access_token = None
        self.token_type = "Bearer"
    
    # ============================================
    # STEP 0: GET ACCESS TOKEN
    # ============================================
    
    async def get_access_token(self) -> Dict[str, Any]:
        """Lấy OAuth access token từ VNPT"""
        try:
            payload = {
                "username": self.config.USERNAME,
                "password": self.config.PASSWORD,
                "client_id": self.config.CLIENT_ID,
                "grant_type": self.config.GRANT_TYPE,
                "client_secret": self.config.CLIENT_SECRET
            }
            
            response = requests.post(
                self.config.AUTH_URL,
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                self.token_type = data.get("token_type", "Bearer")
                
                return {
                    "success": True,
                    "access_token": self.access_token,
                    "expires_in": data.get("expires_in")
                }
            else:
                return {
                    "success": False,
                    "error": f"Authentication failed: {response.status_code}",
                    "message": response.text
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _get_headers(self, include_content_type: bool = True) -> Dict[str, str]:
        """Tạo headers chuẩn cho request"""
        headers = {
            "Authorization": f"{self.token_type} {self.access_token}",
            "Token-id": self.config.TOKEN_ID,
            "Token-key": self.config.TOKEN_KEY,
            "mac-address": self.config.MAC_ADDRESS
        }
        
        if include_content_type:
            headers["Content-Type"] = "application/json"
        
        return headers
    
    def _generate_client_session(self) -> str:
        """Tạo client_session theo format VNPT"""
        timestamp = int(datetime.now().timestamp() * 1000)
        return f"MEDIPASS-WEB_Python_3.0.0_{timestamp}"
    
    # ============================================
    # STEP 1: UPLOAD FILE
    # ============================================
    
    async def upload_file(self, file_data: bytes, title: str = "ekyc_upload", description: str = "") -> Dict[str, Any]:
        """
        Upload file và lấy hash
        ✅ FIX: Đúng endpoint và headers
        """
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            # ✅ ĐÚNG: Endpoint chính thức
            endpoint = f"{self.config.FILE_SERVICE_URL}/addFile"
            
            files = {
                "file": ("image.jpg", file_data, "image/jpeg")
            }
            
            data = {
                "title": title,
                "description": description or "eKYC image upload"
            }
            
            # ✅ ĐÚNG: Headers không có Content-Type cho multipart
            headers = {
                "Authorization": f"{self.token_type} {self.access_token}",
                "Token-id": self.config.TOKEN_ID,
                "Token-key": self.config.TOKEN_KEY,
                "mac-address": self.config.MAC_ADDRESS
            }
            
            response = requests.post(
                endpoint,
                headers=headers,
                files=files,
                data=data,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                obj = data.get("object", {})
                
                return {
                    "success": True,
                    "hash": obj.get("hash"),
                    "file_type": obj.get("fileType", "image"),
                    "file_id": obj.get("id")
                }
            else:
                return {
                    "success": False,
                    "error": f"Upload failed: {response.status_code}",
                    "message": response.text[:500]
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============================================
    # STEP 2: OCR ID CARD (WEB)
    # ============================================
    
    async def ocr_id_card(self, front_hash: str, back_hash: str, card_type: int = 7) -> Dict[str, Any]:
        """
        OCR giấy tờ tùy thân (Web version)
        ✅ FIX: Thêm tham số type bắt buộc
        """
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            # ✅ ĐÚNG: Endpoint cho Web
            endpoint = f"{self.config.AI_WEB_SERVICE_URL}/ocr/id"
            
            # ✅ FIX: Thêm type parameter (7 = CCCD mới)
            payload = {
                "img_front": front_hash,
                "img_back": back_hash,
                "step_id": 0,
                "validate_postcode": True,
                "crop_param": "0,0",
                "client_session": self._generate_client_session(),
                "token": "",
                "type": card_type  # ✅ THÊM - Bắt buộc
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("object", {})
                
                return {
                    "success": True,
                    "data": {
                        "id_number": result.get("id", ""),
                        "full_name": result.get("name", ""),
                        "date_of_birth": result.get("dob", ""),
                        "gender": result.get("sex", ""),
                        "nationality": result.get("nationality", ""),
                        "place_of_origin": result.get("hometown", ""),
                        "place_of_residence": result.get("address", ""),
                        "expiry_date": result.get("doe", ""),
                        "issue_date": result.get("issue_date", ""),
                        "issue_place": result.get("issue_loc", ""),
                        "card_type": result.get("type", ""),
                        "confidence": result.get("confidence", 0),
                        "warnings": result.get("general_warning", ""),
                        "raw_data": result
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"OCR failed: {response.status_code}",
                    "message": response.text[:500]
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============================================
    # STEP 3: LIVENESS CARD CHECK
    # ============================================
    
    async def check_card_liveness(self, card_hash: str, check_front: bool = True) -> Dict[str, Any]:
        """
        Kiểm tra giấy tờ thật/giả (Web version)
        ✅ FIX: Sử dụng endpoint web
        """
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            # ✅ ĐÚNG: Endpoint web
            endpoint = f"{self.config.AI_WEB_SERVICE_URL}/card/liveness"
            
            payload = {
                "img": card_hash,
                "client_session": self._generate_client_session(),
                "token": "",
                "crop_param": "0,0"
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("object", {})
                
                liveness = result.get("liveness", "unknown")
                is_live = (liveness == "success")
                
                return {
                    "success": True,
                    "data": {
                        "is_live": is_live,
                        "liveness": liveness,
                        "liveness_msg": result.get("liveness_msg", ""),
                        "confidence": result.get("confidence", 0)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Liveness check failed: {response.status_code}"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============================================
    # STEP 4: LIVENESS FACE 3D CHECK
    # ============================================
    
    async def check_face_liveness_3d(self, near_hash: str, far_hash: str, scan3d: str = "") -> Dict[str, Any]:
        """
        Kiểm tra khuôn mặt thật/giả 3D (Web version)
        ✅ FIX: Sử dụng endpoint web
        """
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            # ✅ ĐÚNG: Endpoint web
            endpoint = f"{self.config.AI_WEB_SERVICE_URL}/face/liveness-3d"
            
            payload = {
                "near_img": near_hash,
                "far_img": far_hash,
                "scan3d": scan3d,
                "client_session": self._generate_client_session(),
                "token": ""
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("object", {})
                
                liveness = result.get("liveness", "unknown")
                is_live = (liveness == "success")
                
                return {
                    "success": True,
                    "data": {
                        "is_live": is_live,
                        "liveness": liveness,
                        "liveness_msg": result.get("liveness_msg", ""),
                        "confidence": result.get("confidence", 0)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"3D liveness check failed: {response.status_code}"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============================================
    # STEP 5: MASK FACE CHECK
    # ============================================
    
    async def check_face_mask(self, face_hash: str) -> Dict[str, Any]:
        """
        Kiểm tra đeo khẩu trang (Web version)
        ✅ FIX: Sử dụng endpoint web
        """
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            # ✅ ĐÚNG: Endpoint web
            endpoint = f"{self.config.AI_WEB_SERVICE_URL}/face/mask"
            
            payload = {
                "img": face_hash,
                "face_bbox": None,
                "face_lmark": None,
                "client_session": self._generate_client_session()
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("object", {})
                
                return {
                    "success": True,
                    "data": {
                        "has_mask": result.get("mask", False),
                        "confidence": result.get("confidence", 0)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Mask detection failed: {response.status_code}"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============================================
    # STEP 6: COMPARE FACES
    # ============================================
    
    async def compare_faces(self, id_card_hash: str, face_hash: str) -> Dict[str, Any]:
        """
        So sánh khuôn mặt (Web version)
        ✅ FIX: Sử dụng endpoint web
        """
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            # ✅ ĐÚNG: Endpoint web
            endpoint = f"{self.config.AI_WEB_SERVICE_URL}/face/compare"
            
            payload = {
                "img_front": id_card_hash,
                "img_face": face_hash,
                "client_session": self._generate_client_session(),
                "token": ""
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("object", {})
                
                match_result = result.get("msg", "NOMATCH")
                matching_score = result.get("matching", 0) * 100
                
                return {
                    "success": True,
                    "data": {
                        "is_match": (match_result == "MATCH"),
                        "match_result": match_result,
                        "similarity": matching_score,
                        "confidence": result.get("confidence", 0),
                        "warnings": result.get("match_warning", "")
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Face comparison failed: {response.status_code}"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============================================
    # COMPLETE eKYC FLOW (6 STEPS)
    # ============================================
    
    async def complete_ekyc_flow(
        self,
        front_image: bytes,
        back_image: bytes,
        face_image: bytes,
        face_near: bytes = None,
        face_far: bytes = None,
        card_type: int = 7
    ) -> Dict[str, Any]:
        """
        ✅ COMPLETE: Quy trình eKYC 6 bước đầy đủ
        """
        try:
            print("\n" + "="*60)
            print("🚀 BẮT ĐẦU QUY TRÌNH eKYC HOÀN CHỈNH")
            print("="*60 + "\n")
            
            # STEP 0: Ensure access token
            if not self.access_token:
                print("⚠️  Chưa có Access Token, đang lấy...")
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return {"success": False, "error": "Authentication failed", "details": token_result}
                print("✅ Access Token obtained\n")
            
            # STEP 1: Upload images
            print("--- BƯỚC 1: UPLOAD ẢNH ---")
            front_upload = await self.upload_file(front_image, "ID Front", "Mặt trước CCCD")
            if not front_upload.get("success"):
                return {"success": False, "error": "Front image upload failed", "details": front_upload}
            print(f"✅ Front: {front_upload['hash']}")
            
            back_upload = await self.upload_file(back_image, "ID Back", "Mặt sau CCCD")
            if not back_upload.get("success"):
                return {"success": False, "error": "Back image upload failed", "details": back_upload}
            print(f"✅ Back: {back_upload['hash']}")
            
            face_upload = await self.upload_file(face_image, "Face Selfie", "Ảnh chân dung")
            if not face_upload.get("success"):
                return {"success": False, "error": "Face image upload failed", "details": face_upload}
            print(f"✅ Face: {face_upload['hash']}\n")
            
            front_hash = front_upload["hash"]
            back_hash = back_upload["hash"]
            face_hash = face_upload["hash"]
            
            # STEP 2: OCR ID card
            print("--- BƯỚC 2: OCR GIẤY TỜ ---")
            ocr_result = await self.ocr_id_card(front_hash, back_hash, card_type)
            if not ocr_result.get("success"):
                return {"success": False, "error": "OCR failed", "details": ocr_result}
            print(f"✅ Họ tên: {ocr_result['data']['full_name']}")
            print(f"✅ Số CCCD: {ocr_result['data']['id_number']}\n")
            
            # STEP 3: Liveness Card Check
            print("--- BƯỚC 3: LIVENESS CARD ---")
            liveness_front = await self.check_card_liveness(front_hash, check_front=True)
            liveness_back = await self.check_card_liveness(back_hash, check_front=False)
            
            liveness_front_ok = liveness_front.get("data", {}).get("is_live", False)
            liveness_back_ok = liveness_back.get("data", {}).get("is_live", False)
            
            print(f"{'✅' if liveness_front_ok else '⚠️'} Front card: {liveness_front.get('data', {}).get('liveness_msg', 'Unknown')}")
            print(f"{'✅' if liveness_back_ok else '⚠️'} Back card: {liveness_back.get('data', {}).get('liveness_msg', 'Unknown')}\n")
            
            # STEP 4: Liveness Face 3D (Optional)
            face_liveness_3d = None
            if face_near and face_far:
                print("--- BƯỚC 4: LIVENESS FACE 3D ---")
                near_upload = await self.upload_file(face_near, "Face Near")
                far_upload = await self.upload_file(face_far, "Face Far")
                
                if near_upload.get("success") and far_upload.get("success"):
                    face_liveness_3d = await self.check_face_liveness_3d(
                        near_upload["hash"],
                        far_upload["hash"]
                    )
                    if face_liveness_3d.get("success"):
                        print(f"✅ 3D Face: {face_liveness_3d['data']['liveness_msg']}\n")
            
            # STEP 5: Mask Face Check
            print("--- BƯỚC 5: MASK FACE ---")
            mask_result = await self.check_face_mask(face_hash)
            has_mask = mask_result.get("data", {}).get("has_mask", False)
            print(f"{'⚠️' if has_mask else '✅'} Mask: {'Có đeo khẩu trang' if has_mask else 'Không đeo khẩu trang'}\n")
            
            # STEP 6: Compare Faces
            print("--- BƯỚC 6: COMPARE ---")
            compare_result = await self.compare_faces(front_hash, face_hash)
            
            if not compare_result.get("success"):
                return {"success": False, "error": "Face comparison failed", "details": compare_result}
            
            match_result = compare_result["data"]["match_result"]
            matching_score = compare_result["data"]["similarity"]
            
            print("\n" + "="*60)
            print("✅ HOÀN THÀNH QUY TRÌNH eKYC")
            print("="*60)
            print(f"   • Kết quả: {match_result}")
            print(f"   • Độ khớp: {matching_score:.1f}%")
            print(f"   • Họ tên: {ocr_result['data']['full_name']}")
            print(f"   • Số CCCD: {ocr_result['data']['id_number']}")
            print("="*60 + "\n")
            
            # Final result
            success = (match_result == "MATCH" and liveness_front_ok and liveness_back_ok and not has_mask)
            
            return {
                "success": success,
                "match_score": matching_score,
                "match_result": match_result,
                "data": ocr_result["data"],
                "checks": {
                    "card_front_liveness": liveness_front_ok,
                    "card_back_liveness": liveness_back_ok,
                    "face_liveness_3d": face_liveness_3d.get("data", {}).get("is_live") if face_liveness_3d else None,
                    "has_mask": has_mask,
                    "face_match": (match_result == "MATCH")
                },
                "hashes": {
                    "front": front_hash,
                    "back": back_hash,
                    "face": face_hash
                }
            }
            
        except Exception as e:
            return {"success": False, "error": f"Complete eKYC flow failed: {str(e)}"}


# Global instance
vnpt_ekyc_service = VNPTeKYCService()