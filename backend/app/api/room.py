"""
Room & Bed Management API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.room import Room, Bed, RoomType, BedStatus

router = APIRouter()

@router.get("/rooms")
async def get_rooms(
    room_type: str = None,
    department_id: int = None,
    db: Session = Depends(get_db)
):
    """Get all rooms"""
    query = db.query(Room).filter(Room.is_active == True)
    
    if room_type:
        query = query.filter(Room.room_type == RoomType(room_type))
    if department_id:
        query = query.filter(Room.department_id == department_id)
    
    rooms = query.all()
    return [
        {
            "id": r.id,
            "room_number": r.room_number,
            "room_type": r.room_type.value,
            "department_id": r.department_id,
            "total_beds": r.total_beds,
            "available_beds": r.available_beds,
            "is_occupied": r.is_occupied
        }
        for r in rooms
    ]

@router.get("/beds/available")
async def get_available_beds(department_id: int = None, db: Session = Depends(get_db)):
    """Get available beds"""
    query = db.query(Bed).filter(Bed.status == BedStatus.AVAILABLE)
    
    if department_id:
        query = query.join(Room).filter(Room.department_id == department_id)
    
    beds = query.all()
    return [
        {
            "id": b.id,
            "bed_number": b.bed_number,
            "room_id": b.room_id,
            "status": b.status.value
        }
        for b in beds
    ]

@router.put("/beds/{bed_id}/assign")
async def assign_bed(bed_id: int, patient_id: int, db: Session = Depends(get_db)):
    """Assign bed to patient"""
    bed = db.query(Bed).filter(Bed.id == bed_id).first()
    if not bed:
        raise HTTPException(status_code=404, detail="Bed not found")
    
    if bed.status != BedStatus.AVAILABLE:
        raise HTTPException(status_code=400, detail="Bed not available")
    
    bed.status = BedStatus.OCCUPIED
    bed.patient_id = patient_id
    db.commit()
    
    return {"message": "Bed assigned successfully"}

@router.put("/beds/{bed_id}/release")
async def release_bed(bed_id: int, db: Session = Depends(get_db)):
    """Release bed"""
    bed = db.query(Bed).filter(Bed.id == bed_id).first()
    if not bed:
        raise HTTPException(status_code=404, detail="Bed not found")
    
    bed.status = BedStatus.AVAILABLE
    bed.patient_id = None
    db.commit()
    
    return {"message": "Bed released successfully"}
