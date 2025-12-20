"""
VNPT eKYC Service - FIXED COMPLETE VERSION
Sửa lỗi IDG-00000004 token validation
"""
import requests
import json
from typing import Optional, Dict, Any
from datetime import datetime
import os
import base64


class VNPTeKYCConfig:
    """VNPT eKYC Configuration - FIXED"""
    BASE_URL = "https://api.idg.vnpt.vn"
    AUTH_URL = f"{BASE_URL}/auth/oauth/token"
    
    # ✅ FIX: Bỏ /v1 trong file service (theo Postman App)
    FILE_SERVICE_URL = f"{BASE_URL}/file-service"
    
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
    """VNPT eKYC Service - Fixed Complete Version"""
    
    def __init__(self):
        self.config = VNPTeKYCConfig()
        self.access_token = None
        self.token_type = "Bearer"
    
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
            
            print(f"\n🔐 Getting access token...")
            
            response = requests.post(
                self.config.AUTH_URL,
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                self.token_type = data.get("token_type", "Bearer")
                
                print(f"✅ Access token obtained (expires in {data.get('expires_in')}s)")
                
                return {
                    "success": True,
                    "access_token": self.access_token,
                    "expires_in": data.get("expires_in")
                }
            else:
                print(f"❌ Auth failed: {response.status_code}")
                return {
                    "success": False,
                    "error": f"Authentication failed: {response.status_code}",
                    "message": response.text
                }
        except Exception as e:
            print(f"💥 Auth exception: {str(e)}")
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
        """Tạo client_session theo format Web SDK - giữ ngắn gọn"""
        timestamp = int(datetime.now().timestamp() * 1000)
        # ✅ Format ngắn gọn để tránh lỗi IDG-00000004 (vượt quá 255 ký tự)
        return f"WEB_Python_{timestamp}"
    
    async def upload_file(self, file_data: bytes, title: str = "ekyc_upload", description: str = "") -> Dict[str, Any]:
        """Upload file và lấy hash - FIXED"""
        try:
            if not self.access_token:
                print("⚠️  No access token, getting one...")
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            # ✅ FIX: Dùng đúng endpoint như Postman
            endpoint = f"{self.config.FILE_SERVICE_URL}/addFile"
            
            files = {
                "file": ("image.jpg", file_data, "image/jpeg")
            }
            
            data = {
                "title": title,
                "description": description or "eKYC image upload"
            }
            
            headers = {
                "Authorization": f"{self.token_type} {self.access_token}",
                "Token-id": self.config.TOKEN_ID,
                "Token-key": self.config.TOKEN_KEY,
                "mac-address": self.config.MAC_ADDRESS
            }
            
            print(f"📤 Uploading: {title} ({len(file_data)} bytes)")
            
            response = requests.post(
                endpoint,
                headers=headers,
                files=files,
                data=data,
                timeout=self.config.TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # ✅ QUAN TRỌNG: Kiểm tra structure response
                if "object" in data:
                    obj = data["object"]
                    hash_value = obj.get("hash")
                elif "hash" in data:
                    hash_value = data.get("hash")
                else:
                    print(f"⚠️ Unexpected response: {list(data.keys())}")
                    return {
                        "success": False,
                        "error": "Invalid upload response structure",
                        "response": data
                    }
                
                print(f"✅ Hash: {hash_value[:50]}...")
                
                return {
                    "success": True,
                    "hash": hash_value,
                    "file_type": obj.get("fileType", "image") if "object" in data else "image",
                    "file_id": obj.get("id") if "object" in data else None
                }
            else:
                print(f"❌ Upload failed: {response.status_code}")
                print(f"   Response: {response.text[:300]}")
                return {
                    "success": False,
                    "error": f"Upload failed: {response.status_code}",
                    "message": response.text[:500]
                }
        except Exception as e:
            print(f"💥 Upload exception: {str(e)}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": str(e)}
    
    async def ocr_id_card(self, front_hash: str, back_hash: str, card_type: int = None) -> Dict[str, Any]:
        """
        OCR giấy tờ tùy thân - ULTIMATE FIX
        
        Args:
            front_hash: Hash của ảnh mặt trước
            back_hash: Hash của ảnh mặt sau
            card_type: Loại giấy tờ theo VNPT spec
                      - None hoặc -1: Tự động nhận diện (KHUYẾN NGHỊ)
                      - 0: CMND 9 số cũ
                      - 2: CMND 12 số/CCCD không chip
                      - 5: Hộ chiếu
                      - 6: Bằng lái xe
                      - 7: CMND quân đội
                      - 9: CCCD gắn chip (2021+)
                      - 4: Giấy tờ khác
        
        Returns:
            Dict với success, data (thông tin OCR), raw response
        """
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            endpoint = f"{self.config.AI_WEB_SERVICE_URL}/ocr/id"
            
            # ✅ FIX: Theo Postman Web API - dùng config đơn giản nhất
            payload = {
                "img_front": front_hash,
                "img_back": back_hash,
                "step_id": 0,
                "validate_postcode": False,  # ✅ Web dùng False
                "crop_param": "0,0",         # ✅ Web dùng 0,0
                "client_session": self._generate_client_session(),
                "token": "test"              # ✅ Dùng "test" thay vì ""
            }
            
            # ✅ Thêm type nếu được chỉ định
            if card_type is not None:
                # Validate card_type theo spec
                valid_types = [-1, 0, 2, 4, 5, 6, 7, 9]
                if card_type not in valid_types:
                    print(f"   ⚠️  Invalid card_type {card_type}, using auto-detect")
                else:
                    payload["type"] = card_type
                    type_names = {
                        -1: "Auto-detect",
                        0: "CMND 9 số cũ",
                        2: "CMND 12 số/CCCD không chip",
                        4: "Giấy tờ khác",
                        5: "Hộ chiếu",
                        6: "Bằng lái xe",
                        7: "CMND quân đội",
                        9: "CCCD gắn chip"
                    }
                    print(f"   ℹ️  Card type: {card_type} ({type_names.get(card_type, 'Unknown')})")
            else:
                print(f"   ℹ️  Auto-detecting card type (not sending 'type' field)")
            
            print(f"\n🔍 OCR Request:")
            print(f"   Endpoint: {endpoint}")
            print(f"   Front: {front_hash[:60]}...")
            print(f"   Back: {back_hash[:60]}...")
            print(f"   Mode: Auto-detect (API will classify card type)")
            
            headers = self._get_headers()
            
            response = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            print(f"📥 OCR Response: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("object", {})
                
                print(f"✅ OCR Success!")
                print(f"   Name: {result.get('name', 'N/A')}")
                print(f"   ID: {result.get('id', 'N/A')}")
                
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
                print(f"❌ OCR Failed: {response.status_code}")
                
                # ✅ Decode base64 error để xem chi tiết
                try:
                    error_data = response.json()
                    print(f"   Error data: {json.dumps(error_data, indent=2)}")
                    
                    if "dataBase64" in error_data:
                        decoded = base64.b64decode(error_data["dataBase64"]).decode('utf-8')
                        print(f"   Decoded error: {decoded}")
                except Exception as decode_err:
                    print(f"   Could not decode error: {decode_err}")
                
                return {
                    "success": False,
                    "error": f"OCR failed: {response.status_code}",
                    "message": response.text[:1000],
                    "status_code": response.status_code
                }
        except Exception as e:
            print(f"💥 OCR Exception: {str(e)}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": str(e)}
    
    async def check_card_liveness(self, card_hash: str, check_front: bool = True) -> Dict[str, Any]:
        """Kiểm tra giấy tờ thật/giả"""
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            endpoint = f"{self.config.AI_WEB_SERVICE_URL}/card/liveness"
            
            payload = {
                "img": card_hash,
                "client_session": self._generate_client_session(),
                "crop_param": "0,0",
                "token": "test"  # ✅ Consistent với OCR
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
                
                side = "Front" if check_front else "Back"
                print(f"{'✅' if is_live else '⚠️'} Liveness {side}: {result.get('liveness_msg', 'Unknown')}")
                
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
                    "error": f"Liveness check failed: {response.status_code}",
                    "message": response.text[:500]
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def check_face_mask(self, face_hash: str) -> Dict[str, Any]:
        """Kiểm tra đeo khẩu trang"""
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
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
                
                has_mask = result.get("mask", False)
                print(f"{'⚠️' if has_mask else '✅'} Mask: {'Có đeo khẩu trang' if has_mask else 'Không đeo khẩu trang'}")
                
                return {
                    "success": True,
                    "data": {
                        "has_mask": has_mask,
                        "confidence": result.get("confidence", 0)
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Mask detection failed: {response.status_code}",
                    "message": response.text[:500]
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def compare_faces(self, id_card_hash: str, face_hash: str) -> Dict[str, Any]:
        """So sánh khuôn mặt"""
        try:
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return token_result
            
            endpoint = f"{self.config.AI_WEB_SERVICE_URL}/face/compare"
            
            payload = {
                "img_front": id_card_hash,
                "img_face": face_hash,
                "client_session": self._generate_client_session(),
                "token": "test"  # ✅ Consistent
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
                
                print(f"{'✅' if match_result == 'MATCH' else '❌'} Compare: {match_result} ({matching_score:.1f}%)")
                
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
                    "error": f"Face comparison failed: {response.status_code}",
                    "message": response.text[:500]
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def complete_ekyc_flow(
        self,
        front_image: bytes,
        back_image: bytes,
        face_image: bytes,
        face_near: bytes = None,
        face_far: bytes = None,
        card_type: int = None  # ✅ None = auto-detect, 9 = CCCD chip
    ) -> Dict[str, Any]:
        """
        Quy trình eKYC 6 bước đầy đủ - FIXED VERSION
        
        Args:
            card_type: Loại giấy tờ (khuyến nghị để None để tự động)
                      - None: Tự động nhận diện
                      - 9: CCCD gắn chip (2021+) ← ĐÚNG
                      - 2: CMND 12 số/CCCD không chip
                      - 0: CMND 9 số cũ
        
        Steps:
        1. Upload images (front, back, face)
        2. OCR ID card (auto-detect card type)
        3. Check card liveness (front & back)
        4. Check face mask
        5. Compare faces
        
        Returns:
            Dict với success, match_score, match_result, data, checks
        """
        try:
            print("\n" + "="*60)
            print("🚀 BẮT ĐẦU QUY TRÌNH eKYC HOÀN CHỈNH")
            print("="*60)
            
            # STEP 0: Ensure access token
            if not self.access_token:
                token_result = await self.get_access_token()
                if not token_result.get("success"):
                    return {"success": False, "error": "Authentication failed", "details": token_result}
            
            # STEP 1: Upload images
            print("\n📤 BƯỚC 1: UPLOAD ẢNH")
            
            front_upload = await self.upload_file(front_image, "ID Front", "Mặt trước CCCD")
            if not front_upload.get("success"):
                return {"success": False, "error": "Front image upload failed", "details": front_upload}
            
            back_upload = await self.upload_file(back_image, "ID Back", "Mặt sau CCCD")
            if not back_upload.get("success"):
                return {"success": False, "error": "Back image upload failed", "details": back_upload}
            
            face_upload = await self.upload_file(face_image, "Face Selfie", "Ảnh chân dung")
            if not face_upload.get("success"):
                return {"success": False, "error": "Face image upload failed", "details": face_upload}
            
            front_hash = front_upload["hash"]
            back_hash = back_upload["hash"]
            face_hash = face_upload["hash"]
            
            # STEP 2: OCR ID card
            print("\n📋 BƯỚC 2: OCR GIẤY TỜ")
            ocr_result = await self.ocr_id_card(front_hash, back_hash, card_type)
            
            if not ocr_result.get("success"):
                return {
                    "success": False, 
                    "error": f"OCR failed: {ocr_result.get('error')}", 
                    "details": ocr_result
                }
            
            # ✅ Kiểm tra có data không
            if not ocr_result.get("data") or not ocr_result["data"].get("full_name"):
                return {
                    "success": False,
                    "error": "OCR không trích xuất được thông tin từ CCCD",
                    "details": ocr_result
                }
            
            # STEP 3: Check card liveness
            print("\n🔍 BƯỚC 3: LIVENESS CARD")
            liveness_front = await self.check_card_liveness(front_hash, check_front=True)
            liveness_back = await self.check_card_liveness(back_hash, check_front=False)
            
            liveness_front_ok = liveness_front.get("data", {}).get("is_live", False)
            liveness_back_ok = liveness_back.get("data", {}).get("is_live", False)
            
            # STEP 4: Check face mask
            print("\n😷 BƯỚC 4: MASK FACE")
            mask_result = await self.check_face_mask(face_hash)
            has_mask = mask_result.get("data", {}).get("has_mask", False)
            
            # STEP 5: Compare faces
            print("\n👥 BƯỚC 5: COMPARE FACES")
            compare_result = await self.compare_faces(front_hash, face_hash)
            
            if not compare_result.get("success"):
                return {"success": False, "error": "Face comparison failed", "details": compare_result}
            
            match_result = compare_result["data"]["match_result"]
            matching_score = compare_result["data"]["similarity"]
            
            # Final result
            success = (
                match_result == "MATCH" and 
                liveness_front_ok and 
                liveness_back_ok and 
                not has_mask
            )
            
            print("\n" + "="*60)
            if success:
                print("✅ eKYC THÀNH CÔNG!")
            else:
                print("⚠️ eKYC KHÔNG ĐẠT - Kiểm tra các điều kiện")
            print("="*60)
            
            return {
                "success": success,
                "match_score": matching_score,
                "match_result": match_result,
                "data": ocr_result["data"],
                "checks": {
                    "card_front_liveness": liveness_front_ok,
                    "card_back_liveness": liveness_back_ok,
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
            print(f"💥 Exception in complete_ekyc_flow: {str(e)}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": f"Complete eKYC flow failed: {str(e)}"}


# Global instance
vnpt_ekyc_service = VNPTeKYCService()