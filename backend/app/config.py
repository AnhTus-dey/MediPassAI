"""
Configuration management for MediPass AI
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "MediPass AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "sqlite:///./medipass.db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # ===========================
    # VNPT eKYC Settings (THÊM MỚI - PHẦN QUAN TRỌNG NHẤT)
    # ===========================
    # Base URL chính thức cho service bạn đang dùng
    VNPT_BASE_URL: str = "https://api.idg.vnpt.vn"
    
    # Credentials để lấy Access Token (OAuth2 password grant)
    VNPT_USERNAME: str = ""  # Ví dụ: "nat722003@gmail.com" - Điền trong .env
    VNPT_PASSWORD: str = ""  # Ví dụ: "zX^4y7Km"
    
    # Token cố định bắt buộc cho mọi request
    VNPT_TOKEN_ID: str = ""   # Ví dụ: "45fb2e05-921a-4c0c-e063-63199f0afcf4"
    VNPT_TOKEN_KEY: str = ""  # Public key dài (RSA)
    
    # Access Token (nếu có sẵn, service sẽ dùng luôn mà không cần login lại)
    VNPT_ACCESS_TOKEN: str = ""  # Format: "Bearer eyJhbGciOi..."
    
    # Các endpoint riêng (giữ lại nếu dự phòng cho phiên bản khác)
    VNPT_API_BASE_URL: str = "https://api.vnpt.vn"  # Giữ nguyên cũ (nếu cần)
    VNPT_API_KEY: str = ""
    VNPT_EKYC_ENDPOINT: str = "/ekyc/v1"
    VNPT_OCR_ENDPOINT: str = "/ocr/v1"
    VNPT_FACE_ENDPOINT: str = "/face/v1"
    VNPT_SMARTBOT_ENDPOINT: str = "/smartbot/v1"
    
    # Demo mode (khi DEBUG=True thì tự động bật demo để test không gọi API thật)
    DEMO_MODE: bool = False
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB
    ALLOWED_EXTENSIONS: List[str] = ["jpg", "jpeg", "png", "pdf"]
    
    # EMR Settings
    EMR_ENCRYPTION_KEY: str = "your-emr-encryption-key"
    EMR_RETENTION_DAYS: int = 3650  # 10 years
    
    # AI/ML Settings
    RISK_SCORE_THRESHOLD_HIGH: int = 80
    RISK_SCORE_THRESHOLD_MEDIUM: int = 60
    CONFIDENCE_THRESHOLD: float = 0.7
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/medipass.log"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Initialize settings
settings = Settings()


# Helper functions
def get_database_url() -> str:
    """Get database URL based on environment"""
    return settings.DATABASE_URL


def is_production() -> bool:
    """Check if running in production"""
    return settings.ENVIRONMENT.lower() == "production"


def get_vnpt_headers() -> dict:
    """Get headers for VNPT API requests (dự phòng cho phiên bản dùng API Key)"""
    if settings.VNPT_API_KEY:
        return {
            "Authorization": f"Bearer {settings.VNPT_API_KEY}",
            "Content-Type": "application/json"
        }
    return {}