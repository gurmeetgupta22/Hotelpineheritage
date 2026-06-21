from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from database import get_db, Booking, Room
from auth import get_current_admin
from utils.file_handler import save_upload_file
from utils.excel import generate_bookings_excel
from datetime import datetime
import uuid
import json

router = APIRouter(prefix="/api/bookings", tags=["bookings"])

def auto_checkout_past_bookings(db: Session):
    # Only checkout if today's date is strictly greater than the checkout date
    now_date = datetime.utcnow().date()
    # We need to filter and then check manually if db check_out is not purely a date
    bookings = db.query(Booking).filter(Booking.status == "confirmed").all()
    past_bookings = []
    
    for b in bookings:
        if b.check_out and b.check_out.date() < now_date:
            past_bookings.append(b)
    
    for b in past_bookings:
        b.status = "checked_out"
        if b.room:
            b.room.is_available = True
        # SMS sending logic could be hooked here
        # print(f"TODO: Send SMS to {b.mobile} for review link: /?review=true")
    
    if past_bookings:
        db.commit()


def booking_to_dict(b: Booking):
    return {
        "id": b.id,
        "booking_ref": b.booking_ref,
        "room_id": b.room_id,
        "room_number": b.room.room_number if b.room else None,
        "room_type": b.room.room_type if b.room else None,
        "full_name": b.full_name,
        "mobile": b.mobile,
        "email": b.email,
        "state": b.state,
        "address": b.address,
        "id_proof_type": b.id_proof_type,
        "id_proof_path": b.id_proof_path,
        "check_in": b.check_in.isoformat() if b.check_in else None,
        "check_out": b.check_out.isoformat() if b.check_out else None,
        "num_guests": b.num_guests,
        "total_amount": b.total_amount,
        "status": b.status,
        "payment_status": b.payment_status,
        "created_at": b.created_at.isoformat() if b.created_at else None,
    }


@router.post("/")
async def create_booking(
    room_id: int = Form(...),
    full_name: str = Form(...),
    mobile: str = Form(...),
    email: str = Form(""),
    state: str = Form(...),
    address: str = Form(...),
    id_proof_type: str = Form(...),
    check_in: str = Form(...),
    check_out: str = Form(...),
    num_guests: int = Form(...),
    id_proof: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    if not room.is_available:
        raise HTTPException(status_code=400, detail="Room is not available")

    check_in_dt = datetime.fromisoformat(check_in)
    check_out_dt = datetime.fromisoformat(check_out)
    nights = max(1, (check_out_dt - check_in_dt).days)
    total = nights * room.price_per_night

    id_proof_path = None
    if id_proof and id_proof.filename:
        safe_name = full_name.replace(" ", "_").lower()
        id_proof_path = await save_upload_file(id_proof, "id_proofs", prefix=safe_name)

    booking_ref = f"HQR{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:6].upper()}"

    booking = Booking(
        booking_ref=booking_ref,
        room_id=room_id,
        full_name=full_name,
        mobile=mobile,
        email=email or None,
        state=state,
        address=address,
        id_proof_type=id_proof_type,
        id_proof_path=id_proof_path,
        check_in=check_in_dt,
        check_out=check_out_dt,
        num_guests=num_guests,
        total_amount=total,
        status="confirmed",
    )
    db.add(booking)
    # Mark room unavailable
    room.is_available = False
    db.commit()
    db.refresh(booking)
    return booking_to_dict(booking)


@router.get("/")
def get_bookings(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    auto_checkout_past_bookings(db)
    query = db.query(Booking)
    if status:
        query = query.filter(Booking.status == status)
    return [booking_to_dict(b) for b in query.order_by(Booking.created_at.desc()).all()]


@router.get("/export/excel")
def export_excel(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    from fastapi.responses import FileResponse
    bookings = db.query(Booking).order_by(Booking.created_at.desc()).all()
    filepath = generate_bookings_excel(bookings)
    return FileResponse(filepath, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename="bookings.xlsx")


@router.get("/{booking_ref}/confirm")
def get_booking_by_ref(booking_ref: str, db: Session = Depends(get_db)):
    b = db.query(Booking).filter(Booking.booking_ref == booking_ref).first()
    if not b:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking_to_dict(b)


@router.get("/lookup/by-mobile/{mobile}")
def get_bookings_by_mobile(mobile: str, db: Session = Depends(get_db)):
    normalized_mobile = "".join(ch for ch in mobile if ch.isdigit())
    if len(normalized_mobile) < 10:
        raise HTTPException(status_code=400, detail="Enter a valid mobile number")

    bookings = (
        db.query(Booking)
        .filter(Booking.mobile.like(f"%{normalized_mobile[-10:]}"))
        .order_by(Booking.created_at.desc())
        .all()
    )
    return [booking_to_dict(b) for b in bookings]


@router.patch("/{booking_id}/status")
def update_status(booking_id: int, data: dict, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    b = db.query(Booking).filter(Booking.id == booking_id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Booking not found")
    new_status = data.get("status")
    if new_status:
        b.status = new_status
        if new_status in ["rejected", "checked_out", "cancelled"]:
            if b.room:
                b.room.is_available = True
    db.commit()
    return booking_to_dict(b)


@router.delete("/{booking_id}")
def delete_booking(booking_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    b = db.query(Booking).filter(Booking.id == booking_id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Booking not found")
    if b.room and b.status not in ["rejected", "checked_out", "cancelled"]:
        b.room.is_available = True
    db.delete(b)
    db.commit()
    return {"message": "Booking deleted successfully"}


@router.patch("/{booking_id}/cancel")
def user_cancel_booking(booking_id: int, data: dict, db: Session = Depends(get_db)):
    # User provides mobile number to verify
    mobile = data.get("mobile")
    b = db.query(Booking).filter(Booking.id == booking_id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    normalized_db = "".join(ch for ch in b.mobile if ch.isdigit())[-10:]
    normalized_input = "".join(ch for ch in mobile if ch.isdigit())[-10:]
    
    if normalized_db != normalized_input:
        raise HTTPException(status_code=403, detail="Mobile verification failed")
        
    if b.status in ["checked_out", "rejected", "cancelled"]:
        raise HTTPException(status_code=400, detail=f"Booking is already {b.status}")
        
    b.status = "cancelled"
    if b.room:
        b.room.is_available = True
    db.commit()
    return booking_to_dict(b)



@router.get("/stats/summary")
def get_stats(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    auto_checkout_past_bookings(db)
    from sqlalchemy import func
    total = db.query(Booking).count()
    confirmed = db.query(Booking).filter(Booking.status == "confirmed").count()
    pending = db.query(Booking).filter(Booking.status == "pending").count()
    revenue = db.query(func.sum(Booking.total_amount)).filter(Booking.status == "confirmed").scalar() or 0
    total_rooms = db.query(Room).count()
    available_rooms = db.query(Room).filter(Room.is_available == True).count()
    return {
        "total_bookings": total,
        "confirmed": confirmed,
        "pending": pending,
        "revenue": revenue,
        "total_rooms": total_rooms,
        "available_rooms": available_rooms,
        "occupied_rooms": total_rooms - available_rooms
    }
