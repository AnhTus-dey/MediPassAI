"""
Configuration management for MediPass AI
Each VNPT API has its own separate token!
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)


class Settings:
    """Application settings loaded from environment variables"""
    
    # ============================================
    # VNPT API TOKENS (MỖI API MỘT TOKEN RIÊNG!)
    # ============================================
    
    # 1. VNPT eKYC (Smart Check-in)
    VNPT_EKYC_TOKEN: str = os.getenv("VNPT_EKYC_TOKEN", "")
    VNPT_EKYC_URL: str = os.getenv(
        "VNPT_EKYC_URL",
        "https://ekyc.vnpt.vn/api/v1"
    )
    
    # 2. VNPT SmartBot (AI Triage)
    VNPT_SMARTBOT_TOKEN: str = os.getenv("VNPT_SMARTBOT_TOKEN", "")
    VNPT_SMARTBOT_URL: str = os.getenv(
        "VNPT_SMARTBOT_URL",
        "https://aichat.vnpt.vn/api/chat"
    )
    
    # 3. VNPT SmartVision (Computer Vision)
    VNPT_SMARTVISION_TOKEN: str = os.getenv("VNPT_SMARTVISION_TOKEN", "")
    VNPT_SMARTVISION_URL: str = os.getenv(
        "VNPT_SMARTVISION_URL",
        "https://aivision.vnpt.vn/api/v1"
    )
    
    # ============================================
    # JWT AUTHENTICATION
    # ============================================
    
    JWT_SECRET_KEY: str = os.getenv(
        "JWT_SECRET_KEY",
        "medipass-secret-key-change-in-production"
    )
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )
    
    # ============================================
    # APPLICATION SETTINGS
    # ============================================
    
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    CORS_ORIGINS: list = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    
    SERVER_HOST: str = os.getenv("SERVER_HOST", "0.0.0.0")
    SERVER_PORT: int = int(os.getenv("SERVER_PORT", "8000"))
    
    # ============================================
    # DEMO MODE
    # ============================================
    
    # Check if tokens are present
    HAS_EKYC_TOKEN: bool = bool(VNPT_EKYC_TOKEN)
    HAS_SMARTBOT_TOKEN: bool = bool(VNPT_SMARTBOT_TOKEN)
    HAS_SMARTVISION_TOKEN: bool = bool(VNPT_SMARTVISION_TOKEN)
    
    # Auto-enable demo mode if any token missing
    FORCE_DEMO_MODE: bool = os.getenv("FORCE_DEMO_MODE", "False").lower() == "true"
    
    DEMO_MODE: bool = (
        FORCE_DEMO_MODE or
        not HAS_EKYC_TOKEN or
        not HAS_SMARTBOT_TOKEN or
        not HAS_SMARTVISION_TOKEN
    )
    
    @classmethod
    def print_config(cls):
        """Print configuration status (for debugging)"""
        print("\n" + "=" * 60)
        print("MEDIPASS AI - CONFIGURATION STATUS")
        print("=" * 60)
        
        print("\n1. VNPT eKYC (Smart Check-in):")
        print(f"   URL: {cls.VNPT_EKYC_URL}")
        print(f"   Token: {'✅ Configured' if cls.HAS_EKYC_TOKEN else '❌ Missing'}")
        if cls.HAS_EKYC_TOKEN:
            token_preview = cls.VNPT_EKYC_TOKEN[:20] + "..."
            print(f"   Preview: {token_preview}")
        
        print("\n2. VNPT SmartBot (AI Triage):")
        print(f"   URL: {cls.VNPT_SMARTBOT_URL}")
        print(f"   Token: {'✅ Configured' if cls.HAS_SMARTBOT_TOKEN else '❌ Missing'}")
        if cls.HAS_SMARTBOT_TOKEN:
            token_preview = cls.VNPT_SMARTBOT_TOKEN[:20] + "..."
            print(f"   Preview: {token_preview}")
        
        print("\n3. VNPT SmartVision (Computer Vision):")
        print(f"   URL: {cls.VNPT_SMARTVISION_URL}")
        print(f"   Token: {'✅ Configured' if cls.HAS_SMARTVISION_TOKEN else '❌ Missing'}")
        if cls.HAS_SMARTVISION_TOKEN:
            token_preview = cls.VNPT_SMARTVISION_TOKEN[:20] + "..."
            print(f"   Preview: {token_preview}")
        
        print("\n4. Server:")
        print(f"   Host: {cls.SERVER_HOST}")
        print(f"   Port: {cls.SERVER_PORT}")
        print(f"   Debug: {cls.DEBUG}")
        
        print("\n5. Demo Mode:")
        if cls.DEMO_MODE:
            print("   ⚠️  DEMO MODE: ENABLED")
            print("   → Using simulated data")
            missing = []
            if not cls.HAS_EKYC_TOKEN:
                missing.append("eKYC")
            if not cls.HAS_SMARTBOT_TOKEN:
                missing.append("SmartBot")
            if not cls.HAS_SMARTVISION_TOKEN:
                missing.append("SmartVision")
            if missing:
                print(f"   → Missing tokens: {', '.join(missing)}")
            print("   → Add tokens to .env to use real APIs")
        else:
            print("   ✅ REAL MODE: All tokens configured")
            print("   → Using real VNPT APIs")
        
        print("\n" + "=" * 60)
        print("✅ Configuration loaded successfully!")
        print("=" * 60 + "\n")


# Create global settings instance
settings = Settings()

# Print config on import (only in debug mode)
if settings.DEBUG:
    settings.print_config()
