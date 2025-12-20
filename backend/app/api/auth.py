"""
Authentication API - Complete JWT implementation
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.models.patient import Patient
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserProfile, PasswordChange
from app.utils.security import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Register new user"""
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = User(
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        full_name=user_data.full_name,
        phone_number=user_data.phone_number,
        role=UserRole(user_data.role),
        is_verified=False
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create patient record if role is patient
    if user_data.role == "patient":
        patient = Patient(
            full_name=user_data.full_name,
            phone_number=user_data.phone_number,
            email=user_data.email,
            emr_number=f"EMR{new_user.id:06d}"
        )
        db.add(patient)
        db.commit()
        db.refresh(patient)
        
        new_user.patient_id = patient.id
        db.commit()
    
    token = create_access_token(data={
        "sub": str(new_user.id),
        "email": new_user.email,
        "type": new_user.role.value,
        "name": new_user.full_name
    })
    
    return TokenResponse(
        access_token=token,
        user={
            "id": new_user.id,
            "email": new_user.email,
            "full_name": new_user.full_name,
            "role": new_user.role.value,
            "patient_id": new_user.patient_id,
            "doctor_id": new_user.doctor_id
        }
    )


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user"""
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    
    user.last_login = datetime.utcnow()
    db.commit()
    
    token = create_access_token(data={
        "sub": str(user.id),
        "email": user.email,
        "type": user.role.value,
        "name": user.full_name
    })
    
    return TokenResponse(
        access_token=token,
        user={
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role.value,
            "patient_id": user.patient_id,
            "doctor_id": user.doctor_id
        }
    )


@router.get("/me", response_model=UserProfile)
async def get_profile(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get current user profile"""
    user = db.query(User).filter(User.id == int(current_user["id"])).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


@router.put("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change password"""
    user = db.query(User).filter(User.id == int(current_user["id"])).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not verify_password(password_data.old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid old password")
    
    user.password_hash = hash_password(password_data.new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """Logout user"""
    return {"message": "Logged out successfully"}
