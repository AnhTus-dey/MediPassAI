"""
YOLOv8 Vision Service - WITH BOUNDING BOX VISUALIZATION
✅ No API calls, no rate limits, no tokens needed
✅ Fast, reliable, works offline
✅ Auto-downloads yolov8n.pt on first run
✅ Draws bounding boxes on images
"""
from ultralytics import YOLO
from typing import Dict, Any, List, Tuple
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import base64
import os


class YOLOv8Config:
    """YOLOv8 Configuration"""
    # Model path (will auto-download if not exists)
    MODEL_NAME = "yolov8m.pt"  # Nano - fastest, smallest
    
    # Detection confidence threshold
    CONFIDENCE_THRESHOLD = 0.3
    
    # Visualization settings
    BOX_COLOR_PERSON = (0, 255, 0)      # Green for people
    BOX_COLOR_VEHICLE = (255, 0, 0)     # Red for vehicles
    BOX_COLOR_OTHER = (255, 255, 0)     # Yellow for others
    BOX_THICKNESS = 3
    TEXT_COLOR = (255, 255, 255)        # White text
    TEXT_BG_COLOR = (0, 0, 0)           # Black background
    FONT_SIZE = 16
    
    # COCO class IDs
    PERSON_CLASS = 0
    VEHICLE_CLASSES = [1, 2, 3, 5, 7]  # bicycle, car, motorcycle, bus, truck


class YOLOv8VisionService:
    """YOLOv8 Local Vision Service with Visualization"""
    
    def __init__(self):
        self.config = YOLOv8Config()
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load YOLOv8 model (auto-downloads if needed)"""
        try:
            print(f"🚀 Loading YOLOv8 model: {self.config.MODEL_NAME}")
            
            if not os.path.exists(self.config.MODEL_NAME):
                print(f"   📥 Model not found, downloading... (this may take a minute)")
            
            self.model = YOLO(self.config.MODEL_NAME)
            
            print(f"   ✅ Model loaded successfully!")
            print(f"   Model path: {os.path.abspath(self.config.MODEL_NAME)}")
            
        except Exception as e:
            print(f"   ❌ Failed to load model: {str(e)}")
            print(f"   → Make sure you have installed: pip install ultralytics")
            self.model = None
    
    def _prepare_image(self, image_data: bytes) -> Image.Image:
        """Prepare image for inference"""
        try:
            img = Image.open(BytesIO(image_data))
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            return img
            
        except Exception as e:
            print(f"⚠️ Image preparation error: {e}")
            raise
    
    def _get_box_color(self, class_id: int) -> Tuple[int, int, int]:
        """Get color for bounding box based on class"""
        if class_id == self.config.PERSON_CLASS:
            return self.config.BOX_COLOR_PERSON
        elif class_id in self.config.VEHICLE_CLASSES:
            return self.config.BOX_COLOR_VEHICLE
        else:
            return self.config.BOX_COLOR_OTHER
    
    def _draw_boxes(self, img: Image.Image, detections: List[Dict[str, Any]]) -> Image.Image:
        """Draw bounding boxes on image"""
        try:
            # Create a copy to draw on
            img_with_boxes = img.copy()
            draw = ImageDraw.Draw(img_with_boxes)
            
            # Try to load a font
            try:
                font = ImageFont.truetype("arial.ttf", self.config.FONT_SIZE)
            except:
                try:
                    # Try different font path for Linux
                    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", self.config.FONT_SIZE)
                except:
                    # Fallback to default font
                    font = ImageFont.load_default()
            
            for detection in detections:
                box = detection["box"]
                label = detection["label"]
                score = detection["score"]
                class_id = detection["class_id"]
                
                # Get coordinates
                xmin = int(box["xmin"])
                ymin = int(box["ymin"])
                xmax = int(box["xmax"])
                ymax = int(box["ymax"])
                
                # Get box color
                color = self._get_box_color(class_id)
                
                # Draw rectangle
                draw.rectangle(
                    [(xmin, ymin), (xmax, ymax)],
                    outline=color,
                    width=self.config.BOX_THICKNESS
                )
                
                # Prepare label text
                text = f"{label} {score:.2f}"
                
                # Get text bounding box for background
                try:
                    bbox = draw.textbbox((xmin, ymin - 20), text, font=font)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]
                except:
                    # Fallback for older Pillow versions
                    text_width, text_height = draw.textsize(text, font=font)
                
                # Draw text background
                draw.rectangle(
                    [(xmin, ymin - text_height - 4), (xmin + text_width + 4, ymin)],
                    fill=self.config.TEXT_BG_COLOR
                )
                
                # Draw text
                draw.text(
                    (xmin + 2, ymin - text_height - 2),
                    text,
                    fill=self.config.TEXT_COLOR,
                    font=font
                )
            
            return img_with_boxes
            
        except Exception as e:
            print(f"⚠️ Error drawing boxes: {e}")
            return img  # Return original if drawing fails
    
    def _image_to_base64(self, img: Image.Image) -> str:
        """Convert PIL Image to base64 string"""
        try:
            buffer = BytesIO()
            img.save(buffer, format="JPEG", quality=90)
            img_bytes = buffer.getvalue()
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            return f"data:image/jpeg;base64,{img_base64}"
        except Exception as e:
            print(f"⚠️ Error converting to base64: {e}")
            return ""
    
    def _parse_results(self, results) -> List[Dict[str, Any]]:
        """Parse YOLOv8 results to standard format"""
        detections = []
        
        if not results or len(results) == 0:
            return detections
        
        result = results[0]
        boxes = result.boxes
        
        if boxes is None or len(boxes) == 0:
            return detections
        
        for i in range(len(boxes)):
            box = boxes[i]
            
            # Get bounding box coordinates (xyxy format)
            xyxy = box.xyxy[0].cpu().numpy()
            
            # Get class and confidence
            cls = int(box.cls[0].cpu().numpy())
            conf = float(box.conf[0].cpu().numpy())
            
            # Get class name
            class_name = result.names[cls]
            
            detection = {
                "label": class_name,
                "score": conf,
                "box": {
                    "xmin": float(xyxy[0]),
                    "ymin": float(xyxy[1]),
                    "xmax": float(xyxy[2]),
                    "ymax": float(xyxy[3])
                },
                "class_id": cls
            }
            
            detections.append(detection)
        
        return detections
    
    async def detect_objects(self, image_data: bytes, draw_boxes: bool = True) -> Dict[str, Any]:
        """Detect objects using YOLOv8"""
        try:
            if self.model is None:
                return {
                    "success": False,
                    "error": "Model not loaded",
                    "message": "YOLOv8 model chưa được load. Kiểm tra logs."
                }
            
            # Prepare image
            img = self._prepare_image(image_data)
            
            print(f"   🔍 Running inference on image size: {img.size}")
            
            # Run inference
            results = self.model(img, conf=self.config.CONFIDENCE_THRESHOLD, verbose=False)
            
            # Parse results
            detections = self._parse_results(results)
            
            print(f"   ✅ Found {len(detections)} objects")
            
            # Draw boxes if requested
            annotated_image_base64 = None
            if draw_boxes and len(detections) > 0:
                print(f"   🎨 Drawing bounding boxes...")
                img_with_boxes = self._draw_boxes(img, detections)
                annotated_image_base64 = self._image_to_base64(img_with_boxes)
            
            return {
                "success": True,
                "detections": detections,
                "model": "YOLOv8n-local",
                "annotated_image": annotated_image_base64  # Base64 image with boxes
            }
            
        except Exception as e:
            print(f"❌ Detection error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def detect_people(self, image_data: bytes, draw_boxes: bool = True) -> Dict[str, Any]:
        """Detect people in image"""
        try:
            print("👥 Detecting people with YOLOv8 (local)...")
            
            result = await self.detect_objects(image_data, draw_boxes=draw_boxes)
            
            if not result.get("success"):
                return result
            
            detections = result["detections"]
            
            # Filter for person class (class_id = 0 in COCO)
            people = [d for d in detections if d["class_id"] == self.config.PERSON_CLASS]
            
            print(f"   ✅ Found {len(people)} people")
            
            return {
                "success": True,
                "data": {
                    "people_count": len(people),
                    "detections": people,
                    "confidence_scores": [p["score"] for p in people],
                    "bounding_boxes": [p["box"] for p in people],
                    "annotated_image": result.get("annotated_image")  # Include annotated image
                },
                "model": "YOLOv8n-local"
            }
            
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def detect_vehicles(self, image_data: bytes, draw_boxes: bool = True) -> Dict[str, Any]:
        """Detect vehicles in image"""
        try:
            print("🚗 Detecting vehicles with YOLOv8 (local)...")
            
            result = await self.detect_objects(image_data, draw_boxes=draw_boxes)
            
            if not result.get("success"):
                return result
            
            detections = result["detections"]
            
            # Filter for vehicle classes
            vehicle_class_ids = [1, 2, 3, 5, 7]  # bicycle, car, motorcycle, bus, truck
            vehicles = [d for d in detections if d["class_id"] in vehicle_class_ids]
            
            # Count by type
            vehicle_types = {}
            for v in vehicles:
                v_type = v["label"]
                vehicle_types[v_type] = vehicle_types.get(v_type, 0) + 1
            
            print(f"   ✅ Found {len(vehicles)} vehicles: {vehicle_types}")
            
            return {
                "success": True,
                "data": {
                    "total_vehicles": len(vehicles),
                    "detections": vehicles,
                    "vehicle_types": vehicle_types,
                    "confidence_scores": [v["score"] for v in vehicles],
                    "bounding_boxes": [v["box"] for v in vehicles],
                    "annotated_image": result.get("annotated_image")  # Include annotated image
                },
                "model": "YOLOv8n-local"
            }
            
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def analyze_waiting_room(self, image_data: bytes) -> Dict[str, Any]:
        """Analyze waiting room occupancy"""
        try:
            people_result = await self.detect_people(image_data, draw_boxes=True)
            
            if not people_result.get("success"):
                return people_result
            
            people_count = people_result["data"]["people_count"]
            
            # Determine status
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
                    "detections": people_result["data"]["detections"],
                    "confidence_scores": people_result["data"]["confidence_scores"],
                    "annotated_image": people_result["data"].get("annotated_image")
                }
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def parking_lot_monitoring(self, image_data: bytes) -> Dict[str, Any]:
        """Monitor parking lot"""
        try:
            vehicle_result = await self.detect_vehicles(image_data, draw_boxes=True)
            
            if not vehicle_result.get("success"):
                return vehicle_result
            
            vehicle_count = vehicle_result["data"]["total_vehicles"]
            vehicle_types = vehicle_result["data"]["vehicle_types"]
            
            return {
                "success": True,
                "data": {
                    "total_vehicles": vehicle_count,
                    "vehicle_types": vehicle_types,
                    "detections": vehicle_result["data"]["detections"],
                    "confidence_scores": vehicle_result["data"]["confidence_scores"],
                    "message": f"Phát hiện {vehicle_count} phương tiện",
                    "annotated_image": vehicle_result["data"].get("annotated_image")
                }
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def count_people_in_queue(self, image_data: bytes, location: str = "Registration") -> Dict[str, Any]:
        """Count people in queue"""
        try:
            people_result = await self.detect_people(image_data, draw_boxes=True)
            
            if not people_result.get("success"):
                return people_result
            
            count = people_result["data"]["people_count"]
            estimated_wait = count * 5
            
            return {
                "success": True,
                "data": {
                    "queue_count": count,
                    "location": location,
                    "estimated_wait_minutes": estimated_wait,
                    "message": f"Có {count} người đang xếp hàng tại {location}",
                    "detections": people_result["data"]["detections"],
                    "annotated_image": people_result["data"].get("annotated_image")
                }
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}


# Global instance
yolov8_vision_service = YOLOv8VisionService()
