"""
VNPT SmartVision Service - FINAL FIX
✅ Fix: Print full URL for debugging
✅ Fix: Ensure URL is properly passed
"""
import requests
import json
from typing import Optional, Dict, Any, List
from datetime import datetime
import os


class VNPTSmartVisionConfig:
    """VNPT SmartVision Configuration"""
    BASE_URL = "https://api.idg.vnpt.vn"
    FILE_SERVICE_URL = f"{BASE_URL}/file-service/v1"
    DATA_SERVICE_URL = f"{BASE_URL}/data-service/v1/smartvision"
    PROXY_SERVICE_URL = f"{BASE_URL}/proxy-service"
    
    TOKEN_ID = ""
    TOKEN_KEY = ""
    AUTHORIZATION = ""

    
    TIMEOUT = 30


class VNPTSmartVisionService:
    """VNPT SmartVision Service - Final Fixed Implementation"""
    
    def __init__(self):
        self.config = VNPTSmartVisionConfig()
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers without mac-address"""
        return {
            "Authorization": self.config.AUTHORIZATION,
            "Token-id": self.config.TOKEN_ID,
            "Token-key": self.config.TOKEN_KEY,
            "Content-Type": "application/json"
        }
    
    def _get_upload_headers(self) -> Dict[str, str]:
        """Get headers for file upload (multipart/form-data)"""
        return {
            "Authorization": self.config.AUTHORIZATION,
            "Token-id": self.config.TOKEN_ID,
            "Token-key": self.config.TOKEN_KEY
        }
    
    # ============================================
    # UPLOAD IMAGE
    # ============================================
    
    async def upload_image(self, image_data: bytes, title: str = "Vision Analysis") -> Dict[str, Any]:
        """Upload image for analysis"""
        try:
            endpoint = f"{self.config.FILE_SERVICE_URL}/addFile"
            
            files = {
                "file": ("image.jpg", image_data, "image/jpeg")
            }
            
            data = {
                "title": title,
                "description": "SmartVision analysis"
            }
            
            response = requests.post(
                endpoint,
                headers=self._get_upload_headers(),
                files=files,
                data=data,
                timeout=self.config.TIMEOUT
            )
            
            print(f"📤 Upload response: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                obj = data.get("object", {})
                
                hash_value = obj.get("hash")
                file_id = obj.get("id")
                
                print(f"   ✅ Hash: {hash_value}")
                
                return {
                    "success": True,
                    "hash": hash_value,
                    "file_id": file_id
                }
            else:
                print(f"   ❌ Error: {response.text[:200]}")
                return {
                    "success": False,
                    "error": f"Upload failed: {response.status_code}",
                    "detail": response.text[:200]
                }
        except Exception as e:
            print(f"❌ Upload exception: {str(e)}")
            return {"success": False, "error": str(e)}
    
    # ============================================
    # GET DOWNLOAD URL FROM HASH
    # ============================================
    
    async def get_download_url(self, file_hash: str) -> Dict[str, Any]:
        """Get download URL from hash"""
        try:
            endpoint = f"{self.config.PROXY_SERVICE_URL}/url-file"
            
            params = {
                "hash": file_hash
            }
            
            response = requests.get(
                endpoint,
                headers=self._get_headers(),
                params=params,
                timeout=self.config.TIMEOUT
            )
            
            print(f"🔗 Get URL response: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                # ✅ DEBUG: Print full response to see structure
                print(f"   Raw response keys: {list(data.keys())}")
                print(f"   Raw response: {str(data)[:500]}")
                
                # Try multiple possible key names
                url = data.get("url") or data.get("object", {}).get("url") or data.get("data") or ""
                
                print(f"   ✅ Extracted URL: {url[:100] if url else 'EMPTY'}...")
                print(f"   URL length: {len(url)} chars")
                
                if not url or len(url) < 10:
                    return {
                        "success": False,
                        "error": "Empty or invalid URL returned",
                        "debug_keys": list(data.keys()),
                        "debug_response": str(data)[:200]
                    }
                
                return {
                    "success": True,
                    "url": url
                }
            else:
                print(f"   ❌ Error: {response.text[:200]}")
                return {
                    "success": False,
                    "error": f"Get URL failed: {response.status_code}",
                    "detail": response.text[:200]
                }
        except Exception as e:
            print(f"❌ Get URL exception: {str(e)}")
            return {"success": False, "error": str(e)}
    
    # ============================================
    # DETECT PEOPLE
    # ============================================
    
    async def detect_people(self, image_hash: str) -> Dict[str, Any]:
        """Detect people"""
        try:
            # Step 1: Get download URL from hash
            url_result = await self.get_download_url(image_hash)
            if not url_result.get("success"):
                return url_result
            
            image_url = url_result["url"]
            
            # ✅ CRITICAL: Verify URL is not empty
            if not image_url:
                return {
                    "success": False,
                    "error": "Empty URL from get_download_url"
                }
            
            # Step 2: Call detect API with URL
            endpoint = f"{self.config.DATA_SERVICE_URL}/detect-people"
            
            payload = {
                "data": image_url
            }
            
            print(f"👥 Detecting people...")
            print(f"   Endpoint: {endpoint}")
            print(f"   Payload: {json.dumps(payload, indent=2)[:200]}...")
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            print(f"   Response: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("object", {})
                info = result.get("info", {})
                
                people_count = len(info.get("human_bboxs", []))
                print(f"   ✅ Found {people_count} people")
                
                return {
                    "success": True,
                    "data": {
                        "people_count": people_count,
                        "detections": info.get("human_bboxs", []),
                        "scores": info.get("human_scores", []),
                        "classes": info.get("human_class", []),
                        "timestamp": result.get("time")
                    }
                }
            else:
                print(f"   ❌ Error: {response.text[:500]}")
                return {
                    "success": False,
                    "error": f"People detection failed: {response.status_code}",
                    "message": response.text[:500]
                }
        except Exception as e:
            print(f"❌ Detect people exception: {str(e)}")
            return {"success": False, "error": str(e)}
    
    # ============================================
    # DETECT VEHICLE
    # ============================================
    
    async def detect_vehicle(self, image_hash: str, max_objects: int = 10) -> Dict[str, Any]:
        """Detect vehicles"""
        try:
            # Step 1: Get download URL
            url_result = await self.get_download_url(image_hash)
            if not url_result.get("success"):
                return url_result
            
            image_url = url_result["url"]
            
            if not image_url:
                return {
                    "success": False,
                    "error": "Empty URL from get_download_url"
                }
            
            # Step 2: Call detect API
            endpoint = f"{self.config.DATA_SERVICE_URL}/detect-vehicle"
            
            payload = {
                "data": image_url
            }
            
            print(f"🚗 Detecting vehicles...")
            print(f"   URL length: {len(image_url)}")
            
            response = requests.post(
                endpoint,
                headers=self._get_headers(),
                json=payload,
                timeout=self.config.TIMEOUT
            )
            
            print(f"   Response: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("object", {})
                info = result.get("info", {})
                
                # Parse vehicle types
                vehicle_classes = info.get("vehicle_classes", [])
                class_map = {0: "motor", 1: "car", 2: "bus", 3: "truck", 4: "bicycle"}
                vehicle_types = [class_map.get(int(c), "unknown") for c in vehicle_classes]
                
                vehicle_count = len(info.get("vehicle_coords", []))
                print(f"   ✅ Found {vehicle_count} vehicles")
                
                return {
                    "success": True,
                    "data": {
                        "total_vehicles": vehicle_count,
                        "detections": info.get("vehicle_coords", []),
                        "vehicle_types": vehicle_types,
                        "vehicle_probs": info.get("vehicle_probs", []),
                        "license_plates": info.get("lpr", []),
                        "lp_probs": info.get("lp_probs", []),
                        "timestamp": result.get("time")
                    }
                }
            else:
                print(f"   ❌ Error: {response.text[:500]}")
                return {
                    "success": False,
                    "error": f"Vehicle detection failed: {response.status_code}",
                    "detail": response.text[:200]
                }
        except Exception as e:
            print(f"❌ Detect vehicle exception: {str(e)}")
            return {"success": False, "error": str(e)}
    
    # ============================================
    # DETECT FACE
    # ============================================
    
    async def detect_face(self, image_hash: str) -> Dict[str, Any]:
        """Detect faces"""
        try:
            url_result = await self.get_download_url(image_hash)
            if not url_result.get("success"):
                return url_result
            
            image_url = url_result["url"]
            
            if not image_url:
                return {
                    "success": False,
                    "error": "Empty URL from get_download_url"
                }
            
            endpoint = f"{self.config.DATA_SERVICE_URL}/detect-face"
            
            payload = {
                "data": image_url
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
                info = result.get("info", {})
                
                return {
                    "success": True,
                    "data": {
                        "face_count": len(info.get("face_bboxs", [])),
                        "detections": info.get("face_bboxs", []),
                        "scores": info.get("face_scores", []),
                        "landmarks": info.get("face_landmarks", []),
                        "embeddings": info.get("face_embeddings", ""),
                        "timestamp": result.get("time")
                    }
                }
            else:
                return {
                    "success": False,
                    "error": f"Face detection failed: {response.status_code}",
                    "detail": response.text[:200]
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # ============================================
    # MEDIPASS USE CASES
    # ============================================
    
    async def analyze_waiting_room(self, image_data: bytes) -> Dict[str, Any]:
        """Analyze waiting room"""
        try:
            print("🏥 Analyzing waiting room...")
            
            # 1. Upload image
            upload_result = await self.upload_image(image_data, "Waiting Room")
            if not upload_result.get("success"):
                return upload_result
            
            image_hash = upload_result["hash"]
            
            # 2. Detect people
            people_result = await self.detect_people(image_hash)
            
            if people_result.get("success"):
                people_count = people_result["data"]["people_count"]
                
                # Determine crowding level
                if people_count == 0:
                    status = "empty"
                    message = "Phòng chờ trống"
                elif people_count <= 5:
                    status = "low"
                    message = "Phòng chờ ít người"
                elif people_count <= 15:
                    status = "moderate"
                    message = "Phòng chờ đông vừa"
                else:
                    status = "crowded"
                    message = "Phòng chờ đông người"
                
                return {
                    "success": True,
                    "data": {
                        "people_count": people_count,
                        "status": status,
                        "message": message,
                        "detections": people_result["data"]["detections"]
                    }
                }
            else:
                return people_result
        except Exception as e:
            print(f"❌ Waiting room analysis exception: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def parking_lot_monitoring(self, image_data: bytes) -> Dict[str, Any]:
        """Monitor parking lot"""
        try:
            print("🅿️ Monitoring parking lot...")
            
            upload_result = await self.upload_image(image_data, "Parking Lot")
            if not upload_result.get("success"):
                return upload_result
            
            image_hash = upload_result["hash"]
            
            vehicle_result = await self.detect_vehicle(image_hash)
            
            if vehicle_result.get("success"):
                vehicle_count = vehicle_result["data"]["total_vehicles"]
                vehicle_types = vehicle_result["data"]["vehicle_types"]
                
                # Count by type
                type_counts = {}
                for v_type in vehicle_types:
                    type_counts[v_type] = type_counts.get(v_type, 0) + 1
                
                return {
                    "success": True,
                    "data": {
                        "total_vehicles": vehicle_count,
                        "vehicle_types": type_counts,
                        "detections": vehicle_result["data"]["detections"],
                        "license_plates": vehicle_result["data"]["license_plates"],
                        "message": f"Phát hiện {vehicle_count} phương tiện"
                    }
                }
            else:
                return vehicle_result
        except Exception as e:
            print(f"❌ Parking monitoring exception: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def verify_patient_identity(self, image_data: bytes) -> Dict[str, Any]:
        """Verify single person for identity check"""
        try:
            upload_result = await self.upload_image(image_data, "Identity Check")
            if not upload_result.get("success"):
                return upload_result
            
            face_result = await self.detect_face(upload_result["hash"])
            
            if face_result.get("success"):
                face_count = face_result["data"]["face_count"]
                
                if face_count == 0:
                    return {
                        "success": False,
                        "error": "No face detected",
                        "message": "Không phát hiện khuôn mặt"
                    }
                elif face_count == 1:
                    return {
                        "success": True,
                        "data": {
                            "face_detected": True,
                            "detections": face_result["data"]["detections"],
                            "landmarks": face_result["data"]["landmarks"],
                            "message": "Phát hiện 1 khuôn mặt"
                        }
                    }
                else:
                    return {
                        "success": False,
                        "error": "Multiple faces detected",
                        "message": f"Phát hiện {face_count} khuôn mặt"
                    }
            else:
                return face_result
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def count_people_in_queue(self, queue_image: bytes, location: str = "Registration") -> Dict[str, Any]:
        """Count people in queue"""
        try:
            upload_result = await self.upload_image(queue_image, f"Queue {location}")
            if not upload_result.get("success"):
                return upload_result
            
            people_result = await self.detect_people(upload_result["hash"])
            
            if people_result.get("success"):
                count = people_result["data"]["people_count"]
                estimated_wait = count * 5
                
                return {
                    "success": True,
                    "data": {
                        "queue_count": count,
                        "location": location,
                        "estimated_wait_minutes": estimated_wait,
                        "message": f"Có {count} người đang xếp hàng tại {location}"
                    }
                }
            else:
                return people_result
        except Exception as e:
            return {"success": False, "error": str(e)}


# Global instance
vnpt_smartvision_service = VNPTSmartVisionService()