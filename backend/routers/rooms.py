from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import json
from database import get_db, Room
from auth import get_current_admin
from utils.file_handler import save_upload_file, delete_file

router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.get("/")
def get_rooms(
    room_type: Optional[str] = None,
    is_ac: Optional[bool] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    capacity: Optional[int] = None,
    available_only: bool = False,
    db: Session = Depends(get_db)
):
    query = db.query(Room)
    if room_type:
        query = query.filter(Room.room_type == room_type)
    if is_ac is not None:
        query = query.filter(Room.is_ac == is_ac)
    if min_price is not None:
        query = query.filter(Room.price_per_night >= min_price)
    if max_price is not None:
        query = query.filter(Room.price_per_night <= max_price)
    if capacity:
        query = query.filter(Room.capacity >= capacity)
    if available_only:
        query = query.filter(Room.is_available == True)
    rooms = query.all()
    return [room_to_dict(r) for r in rooms]


@router.get("/{room_id}")
def get_room(room_id: int, db: Session = Depends(get_db)):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room_to_dict(room)


@router.post("/")
async def create_room(
    room_number: str = Form(...),
    floor: int = Form(...),
    room_type: str = Form(...),
    price_per_night: float = Form(...),
    capacity: int = Form(...),
    is_ac: bool = Form(True),
    description: str = Form(""),
    amenities: str = Form("[]"),
    images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    existing = db.query(Room).filter(Room.room_number == room_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Room number already exists")

    image_paths = []
    for img in images:
        if img.filename:
            path = await save_upload_file(img, "rooms", prefix=f"room_{room_number}")
            image_paths.append(path)

    room = Room(
        room_number=room_number,
        floor=floor,
        room_type=room_type,
        price_per_night=price_per_night,
        capacity=capacity,
        is_ac=is_ac,
        description=description,
        amenities=amenities,
        images=json.dumps(image_paths)
    )
    db.add(room)
    db.commit()
    db.refresh(room)
    return room_to_dict(room)


@router.put("/{room_id}")
async def update_room(
    room_id: int,
    room_number: str = Form(...),
    floor: int = Form(...),
    room_type: str = Form(...),
    price_per_night: float = Form(...),
    capacity: int = Form(...),
    is_ac: bool = Form(True),
    is_available: bool = Form(True),
    description: str = Form(""),
    amenities: str = Form("[]"),
    images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    for img in images:
        if img.filename:
            path = await save_upload_file(img, "rooms", prefix=f"room_{room_number}")
            existing_imgs = json.loads(room.images or "[]")
            existing_imgs.append(path)
            room.images = json.dumps(existing_imgs)

    room.room_number = room_number
    room.floor = floor
    room.room_type = room_type
    room.price_per_night = price_per_night
    room.capacity = capacity
    room.is_ac = is_ac
    room.is_available = is_available
    room.description = description
    room.amenities = amenities
    db.commit()
    return room_to_dict(room)


@router.delete("/{room_id}")
def delete_room(room_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    for img in json.loads(room.images or "[]"):
        delete_file(img)
    db.delete(room)
    db.commit()
    return {"message": "Room deleted"}


@router.patch("/{room_id}/availability")
def toggle_availability(room_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    room.is_available = not room.is_available
    db.commit()
    return {"is_available": room.is_available}


def room_to_dict(room: Room):
    return {
        "id": room.id,
        "room_number": room.room_number,
        "floor": room.floor,
        "room_type": room.room_type,
        "price_per_night": room.price_per_night,
        "capacity": room.capacity,
        "is_ac": room.is_ac,
        "is_available": room.is_available,
        "description": room.description,
        "amenities": json.loads(room.amenities or "[]"),
        "images": json.loads(room.images or "[]"),
        "created_at": room.created_at.isoformat() if room.created_at else None
    }
