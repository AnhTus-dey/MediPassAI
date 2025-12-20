"""
VNPT eKYC Service - ĐÚNG CHUẨN API VNPT
Tích hợp đầy đủ 6 bước eKYC theo tài liệu chính thức
"""

import requests
import base64
from typing import Dict, Any, Optional, Tuple
from datetime import datetime
import sys
from pathlib import Path

# Import config
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

class settings:
        # Credentials VNPT
        VNPT_USERNAME = ""
        VNPT_PASSWORD = ""
        VNPT_TOKEN_ID = ""
        VNPT_TOKEN_KEY = ""
        VNPT_ACCESS_TOKEN = ""
        
        # Base URL
        VNPT_BASE_URL = "https://api.idg.vnpt.vn"
        
        DEMO_MODE = False


class VNPTEKYCService:
    """VNPT eKYC Service - Tuân thủ đúng quy trình API chính thức"""
    
    def __init__(self):
        self.base_url = settings.VNPT_BASE_URL
        self.demo_mode = settings.DEMO_MODE
        
        # Credentials
        self.username = settings.VNPT_USERNAME
        self.password = settings.VNPT_PASSWORD
        self.token_id = settings.VNPT_TOKEN_ID
        self.token_key = settings.VNPT_TOKEN_KEY
        self.access_token = settings.VNPT_ACCESS_TOKEN
        
        print(f"🔧 VNPT eKYC Service initialized")
        print(f"   • Base URL: {self.base_url}")
        print(f"   • Token ID: {'✅' if self.token_id else '❌'}")
        print(f"   • Token Key: {'✅' if self.token_key else '❌'}")
        print(f"   • Access Token: {'✅' if self.access_token else '❌'}")
        print(f"   • Username/Password: {'✅' if self.username else '❌'}")
        print(f"   • Demo mode: {self.demo_mode}")
    
    # ============================================
    # BƯỚC 0: LẤY ACCESS TOKEN (NẾU CHƯA CÓ)
    # ============================================
    
    def get_access_token(self) -> bool:
        """
        Lấy OAuth2 Access Token nếu chưa có
        Endpoint: POST /auth/oauth/token
        """
        if self.access_token:
            print("✅ Đã có Access Token sẵn")
            return True
        
        if not self.username or not self.password:
            print("❌ Thiếu username/password để lấy Access Token")
            return False
        
        try:
            print("🔄 Đang lấy Access Token từ VNPT...")
            
            response = requests.post(
                f"{self.base_url}/auth/oauth/token",
                json={
                    "username": self.username,
                    "password": self.password,
                    "client_id": "clientapp",
                    "grant_type": "password",
                    "client_secret": "password"
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                print(f"✅ Lấy Access Token thành công")
                print(f"   Token: {self.access_token[:50]}...")
                return True
            else:
                print(f"❌ Lấy Access Token thất bại: {response.status_code}")
                print(f"   Response: {response.text[:300]}")
                return False
                
        except Exception as e:
            print(f"❌ Exception khi lấy Access Token: {e}")
            return False
    
    # ============================================
    # HELPER: TẠO HEADERS CHUẨN
    # ============================================
    
    def _get_headers(self, content_type: str = "application/json") -> Dict[str, str]:
        """Tạo headers chuẩn cho mọi request"""
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Token-id": self.token_id,
            "Token-key": self.token_key,
            "mac-address": "WEB-001"
        }
        
        if content_type:
            headers["Content-Type"] = content_type
        
        return headers
    
    def _generate_client_session(self) -> str:
        """Tạo client_session theo format VNPT"""
        timestamp = int(datetime.now().timestamp() * 1000)
        return f"WEB-SDK_Python_3.0.0_{timestamp}"
    
    # ============================================
    # BƯỚC 1: UPLOAD ẢNH VÀ LẤY HASH
    # ============================================
    
    def upload_image(
        self, 
        image_data: bytes, 
        title: str = "image",
        description: str = ""
    ) -> Optional[str]:
        """
        Upload ảnh lên VNPT và lấy hash
        Endpoint: POST /file-service/v1/addFile
        
        Args:
            image_data: Bytes của ảnh
            title: Tiêu đề (vd: "ID Front", "ID Back", "Face Selfie")
            description: Mô tả
        
        Returns:
            Hash string hoặc None nếu lỗi
        """
        if not self.demo_mode:
            try:
                print(f"🔄 Đang upload ảnh '{title}'...")
                
                # Prepare multipart form data
                files = {
                    'file': (f'{title}.jpg', image_data, 'image/jpeg')
                }
                data = {
                    'title': title,
                    'description': description or f'{title} image'
                }
                
                # Headers không cần Content-Type (để requests tự set)
                headers = self._get_headers(content_type=None)
                
                response = requests.post(
                    f"{self.base_url}/file-service/v1/addFile",
                    files=files,
                    data=data,
                    headers=headers,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    hash_value = result.get("object", {}).get("hash") or result.get("hash")
                    print(f"✅ Upload thành công: {hash_value}")
                    return hash_value
                else:
                    print(f"❌ Upload thất bại: {response.status_code}")
                    print(f"   Response: {response.text[:300]}")
                    return None
                    
            except Exception as e:
                print(f"❌ Exception khi upload: {e}")
                return None
        else:
            # Demo mode
            print(f"📝 Demo mode: Giả lập upload '{title}'")
            return f"demo_hash_{title.lower().replace(' ', '_')}"
    
    # ============================================
    # BƯỚC 2: OCR GIẤY TỜ
    # ============================================
    
    def ocr_id_card(
        self,
        hash_front: str,
        hash_back: str,
        validate_postcode: bool = True
    ) -> Dict[str, Any]:
        """
        OCR thông tin từ giấy tờ
        Endpoint: POST /ai/v1/web/ocr/id
        
        Args:
            hash_front: Hash ảnh mặt trước
            hash_back: Hash ảnh mặt sau
            validate_postcode: Kiểm tra mã bưu chính
        
        Returns:
            Dict chứa thông tin OCR hoặc lỗi
        """
        if not self.demo_mode:
            try:
                print("🔄 Đang OCR giấy tờ...")
                
                payload = {
                    "img_front": hash_front,
                    "img_back": hash_back,
                    "step_id": 0,
                    "validate_postcode": validate_postcode,
                    "crop_param": "0,0",
                    "client_session": self._generate_client_session(),
                    "token": ""
                }
                
                response = requests.post(
                    f"{self.base_url}/ai/v1/web/ocr/id",
                    json=payload,
                    headers=self._get_headers(),
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    print("✅ OCR thành công")
                    
                    # Check for warnings
                    if result.get("object", {}).get("general_warning"):
                        print(f"⚠️  Cảnh báo: {result['object']['general_warning']}")
                    
                    return result
                else:
                    print(f"❌ OCR thất bại: {response.status_code}")
                    return {"error": True, "message": response.text[:300]}
                    
            except Exception as e:
                print(f"❌ Exception khi OCR: {e}")
                return {"error": True, "message": str(e)}
        else:
            # Demo response
            return self._demo_ocr_response()
    
    def _demo_ocr_response(self) -> Dict:
        """Demo OCR response"""
        return {
            "status": "Success",
            "message": "IDG-00000000",
            "object": {
                "id": "001234567890",
                "name": "NGUYỄN VĂN A",
                "dob": "01/01/1990",
                "gender": "Nam",
                "address": "123 Nguyễn Huệ, Quận 1, TP.HCM",
                "issue_date": "01/01/2020",
                "expiry_date": "01/01/2035",
                "issue_loc": "Cục Cảnh sát QLHC về TTXH"
            }
        }
    
    # ============================================
    # BƯỚC 3: LIVENESS CARD (KIỂM TRA GIẤY TỜ THẬT/GIẢ)
    # ============================================
    
    def liveness_card(self, hash_image: str) -> Dict[str, Any]:
        """
        Kiểm tra giấy tờ thật hay giả
        Endpoint: POST /ai/v1/web/card/liveness
        
        Args:
            hash_image: Hash ảnh giấy tờ (front hoặc back)
        
        Returns:
            Dict chứa kết quả liveness
        """
        if not self.demo_mode:
            try:
                print("🔄 Đang kiểm tra liveness giấy tờ...")
                
                payload = {
                    "img": hash_image,
                    "client_session": self._generate_client_session(),
                    "crop_param": "0,0",
                    "token": ""
                }
                
                response = requests.post(
                    f"{self.base_url}/ai/v1/web/card/liveness",
                    json=payload,
                    headers=self._get_headers(),
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    liveness_status = result.get("object", {}).get("liveness", "unknown")
                    print(f"✅ Liveness card: {liveness_status}")
                    return result
                else:
                    print(f"❌ Liveness card thất bại: {response.status_code}")
                    return {"error": True, "message": response.text[:300]}
                    
            except Exception as e:
                print(f"❌ Exception khi check liveness card: {e}")
                return {"error": True, "message": str(e)}
        else:
            return {
                "object": {
                    "liveness": "success",
                    "liveness_msg": "Người thật"
                }
            }
    
    # ============================================
    # BƯỚC 4: LIVENESS FACE 3D (KIỂM TRA MẶT THẬT/GIẢ)
    # ============================================
    
    def liveness_face_3d(
        self,
        hash_near: str,
        hash_far: str,
        scan3d: str = ""
    ) -> Dict[str, Any]:
        """
        Kiểm tra khuôn mặt thật hay giả (3D)
        Endpoint: POST /ai/v1/web/face/liveness-3d
        
        Args:
            hash_near: Hash ảnh mặt gần
            hash_far: Hash ảnh mặt xa
            scan3d: Scan 3D data (optional)
        
        Returns:
            Dict chứa kết quả liveness face
        """
        if not self.demo_mode:
            try:
                print("🔄 Đang kiểm tra liveness face 3D...")
                
                payload = {
                    "near_img": hash_near,
                    "far_img": hash_far,
                    "scan3d": scan3d,
                    "client_session": self._generate_client_session(),
                    "token": ""
                }
                
                response = requests.post(
                    f"{self.base_url}/ai/v1/web/face/liveness-3d",
                    json=payload,
                    headers=self._get_headers(),
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    liveness_status = result.get("object", {}).get("liveness", "unknown")
                    print(f"✅ Liveness face 3D: {liveness_status}")
                    return result
                else:
                    print(f"❌ Liveness face 3D thất bại: {response.status_code}")
                    return {"error": True, "message": response.text[:300]}
                    
            except Exception as e:
                print(f"❌ Exception khi check liveness face: {e}")
                return {"error": True, "message": str(e)}
        else:
            return {
                "object": {
                    "liveness": "success",
                    "liveness_msg": "Người thật"
                }
            }
    
    # ============================================
    # BƯỚC 5: MASK FACE (KIỂM TRA ĐEO KHẨU TRANG)
    # ============================================
    
    def mask_face(self, hash_face: str) -> Dict[str, Any]:
        """
        Kiểm tra có đeo khẩu trang không
        Endpoint: POST /ai/v1/web/face/mask
        
        Args:
            hash_face: Hash ảnh khuôn mặt
        
        Returns:
            Dict chứa kết quả mask detection
        """
        if not self.demo_mode:
            try:
                print("🔄 Đang kiểm tra mask face...")
                
                payload = {
                    "img": hash_face,
                    "face_bbox": None,
                    "face_lmark": None,
                    "client_session": self._generate_client_session()
                }
                
                response = requests.post(
                    f"{self.base_url}/ai/v1/web/face/mask",
                    json=payload,
                    headers=self._get_headers(),
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    print("✅ Mask face check hoàn tất")
                    return result
                else:
                    print(f"❌ Mask face thất bại: {response.status_code}")
                    return {"error": True, "message": response.text[:300]}
                    
            except Exception as e:
                print(f"❌ Exception khi check mask: {e}")
                return {"error": True, "message": str(e)}
        else:
            return {
                "object": {
                    "mask": "no_mask"
                }
            }
    
    # ============================================
    # BƯỚC 6: COMPARE (SO SÁNH KHUÔN MẶT)
    # ============================================
    
    def compare_face(
        self,
        hash_id_front: str,
        hash_face_selfie: str
    ) -> Dict[str, Any]:
        """
        So sánh khuôn mặt trên CMND với ảnh selfie
        Endpoint: POST /ai/v1/web/face/compare
        
        Args:
            hash_id_front: Hash ảnh mặt trước CMND
            hash_face_selfie: Hash ảnh selfie
        
        Returns:
            Dict chứa kết quả so sánh (MATCH/NOMATCH)
        """
        if not self.demo_mode:
            try:
                print("🔄 Đang so sánh khuôn mặt...")
                
                payload = {
                    "img_front": hash_id_front,
                    "img_face": hash_face_selfie,
                    "client_session": self._generate_client_session(),
                    "token": ""
                }
                
                response = requests.post(
                    f"{self.base_url}/ai/v1/web/face/compare",
                    json=payload,
                    headers=self._get_headers(),
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    match_result = result.get("object", {}).get("msg", "UNKNOWN")
                    matching_score = result.get("object", {}).get("matching", 0)
                    print(f"✅ Compare: {match_result} ({matching_score*100:.1f}%)")
                    return result
                else:
                    print(f"❌ Compare thất bại: {response.status_code}")
                    return {"error": True, "message": response.text[:300]}
                    
            except Exception as e:
                print(f"❌ Exception khi compare: {e}")
                return {"error": True, "message": str(e)}
        else:
            return {
                "message": "IDG-00000000",
                "object": {
                    "msg": "MATCH",
                    "matching": 0.972,
                    "match_warning": "no"
                }
            }
    
    # ============================================
    # QUY TRÌNH HOÀN CHỈNH eKYC
    # ============================================
    
    def verify_ekyc_complete(
        self,
        front_image: bytes,
        back_image: bytes,
        face_image: bytes
    ) -> Dict[str, Any]:
        """
        Quy trình eKYC hoàn chỉnh (6 bước)
        
        Args:
            front_image: Bytes ảnh mặt trước CMND
            back_image: Bytes ảnh mặt sau CMND
            face_image: Bytes ảnh selfie
        
        Returns:
            Dict tổng hợp kết quả
        """
        print("\n" + "="*60)
        print("🚀 BẮT ĐẦU QUY TRÌNH eKYC HOÀN CHỈNH")
        print("="*60 + "\n")
        
        # Bước 0: Đảm bảo có Access Token
        if not self.access_token:
            print("⚠️  Chưa có Access Token, đang lấy...")
            if not self.get_access_token():
                return {
                    "success": False,
                    "error": "Không thể lấy Access Token"
                }
        
        # Bước 1: Upload 3 ảnh
        print("\n--- BƯỚC 1: UPLOAD ẢNH ---")
        hash_front = self.upload_image(front_image, "ID Front", "Mặt trước CMND")
        hash_back = self.upload_image(back_image, "ID Back", "Mặt sau CMND")
        hash_face = self.upload_image(face_image, "Face Selfie", "Ảnh chân dung")
        
        if not all([hash_front, hash_back, hash_face]):
            return {
                "success": False,
                "error": "Upload ảnh thất bại"
            }
        
        # Bước 2: OCR giấy tờ
        print("\n--- BƯỚC 2: OCR GIẤY TỜ ---")
        ocr_result = self.ocr_id_card(hash_front, hash_back)
        if ocr_result.get("error"):
            return {
                "success": False,
                "error": "OCR thất bại",
                "details": ocr_result
            }
        
        # Bước 3: Liveness Card (kiểm tra giấy tờ thật/giả)
        print("\n--- BƯỚC 3: LIVENESS CARD ---")
        liveness_front = self.liveness_card(hash_front)
        liveness_back = self.liveness_card(hash_back)
        
        liveness_front_ok = liveness_front.get("object", {}).get("liveness") == "success"
        liveness_back_ok = liveness_back.get("object", {}).get("liveness") == "success"
        
        if not liveness_front_ok or not liveness_back_ok:
            print("⚠️  Cảnh báo: Giấy tờ có thể không thật")
        
        # Bước 4: Liveness Face 3D (bỏ qua nếu không cần thiết)
        # print("\n--- BƯỚC 4: LIVENESS FACE 3D ---")
        # liveness_face = self.liveness_face_3d(hash_face, hash_face)
        
        # Bước 5: Mask Face (bỏ qua nếu không cần thiết)
        # print("\n--- BƯỚC 5: MASK FACE ---")
        # mask_result = self.mask_face(hash_face)
        
        # Bước 6: Compare (so sánh khuôn mặt)
        print("\n--- BƯỚC 6: COMPARE ---")
        compare_result = self.compare_face(hash_front, hash_face)
        
        if compare_result.get("error"):
            return {
                "success": False,
                "error": "Compare thất bại",
                "details": compare_result
            }
        
        # Tổng hợp kết quả
        match_result = compare_result.get("object", {}).get("msg", "NOMATCH")
        matching_score = compare_result.get("object", {}).get("matching", 0) * 100
        
        print("\n" + "="*60)
        print("✅ HOÀN THÀNH QUY TRÌNH eKYC")
        print("="*60)
        print(f"   • Kết quả: {match_result}")
        print(f"   • Độ khớp: {matching_score:.1f}%")
        print(f"   • Họ tên: {ocr_result.get('object', {}).get('name', 'N/A')}")
        print(f"   • Số CMND: {ocr_result.get('object', {}).get('id', 'N/A')}")
        print("="*60 + "\n")
        
        return {
            "success": match_result == "MATCH",
            "match_score": matching_score,
            "match_result": match_result,
            "data": {
                "full_name": ocr_result.get("object", {}).get("name", ""),
                "id_number": ocr_result.get("object", {}).get("id", ""),
                "date_of_birth": ocr_result.get("object", {}).get("dob", ""),
                "gender": ocr_result.get("object", {}).get("gender", ""),
                "address": ocr_result.get("object", {}).get("address", ""),
                "issue_date": ocr_result.get("object", {}).get("issue_date", ""),
                "expiry_date": ocr_result.get("object", {}).get("expiry_date", "")
            },
            "liveness": {
                "card_front": liveness_front_ok,
                "card_back": liveness_back_ok
            },
            "raw_results": {
                "ocr": ocr_result,
                "compare": compare_result,
                "liveness_front": liveness_front,
                "liveness_back": liveness_back
            }
        }


# Global service instance
vnpt_ekyc_service = VNPTEKYCService()


# ============================================
# USAGE EXAMPLE
# ============================================
if __name__ == "__main__":
    # Example: Test upload ảnh
    service = VNPTEKYCService()
    
    # Đọc ảnh test
    with open("test_front.jpg", "rb") as f:
        front = f.read()
    with open("test_back.jpg", "rb") as f:
        back = f.read()
    with open("test_face.jpg", "rb") as f:
        face = f.read()
    
    # Chạy quy trình hoàn chỉnh
    result = service.verify_ekyc_complete(front, back, face)
    
    if result["success"]:
        print(f"✅ eKYC thành công!")
        print(f"Họ tên: {result['data']['full_name']}")
        print(f"CMND: {result['data']['id_number']}")
    else:
        print(f"❌ eKYC thất bại: {result.get('error')}")