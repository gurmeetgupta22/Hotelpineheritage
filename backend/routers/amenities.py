from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from database import get_db, Amenity
from auth import get_current_admin
from utils.file_handler import save_upload_file
import os

router = APIRouter(prefix="/api/amenities", tags=["amenities"])

@router.get("/")
def get_amenities(db: Session = Depends(get_db)):
    return db.query(Amenity).all()

@router.post("/")
async def add_amenity(
    title: str = Form(...),
    description: str = Form(...),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    path = await save_upload_file(image, "amenities")
    amenity = Amenity(
        title=title,
        description=description,
        image_path=path
    )
    db.add(amenity)
    db.commit()
    db.refresh(amenity)
    return amenity

@router.put("/{amenity_id}")
async def update_amenity(
    amenity_id: int,
    title: str = Form(...),
    description: str = Form(...),
    image: UploadFile = File(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    amenity = db.query(Amenity).filter(Amenity.id == amenity_id).first()
    if not amenity:
        raise HTTPException(status_code=404, detail="Amenity not found")
    amenity.title = title
    amenity.description = description
    if image and image.filename:
        # Delete old image
        if amenity.image_path and os.path.exists(amenity.image_path):
            try: os.remove(amenity.image_path)
            except: pass
        amenity.image_path = await save_upload_file(image, "amenities")
    db.commit()
    db.refresh(amenity)
    return amenity

@router.delete("/{amenity_id}")
def delete_amenity(amenity_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    amenity = db.query(Amenity).filter(Amenity.id == amenity_id).first()
    if not amenity:
        raise HTTPException(status_code=404, detail="Amenity not found")
    if amenity.image_path and os.path.exists(amenity.image_path):
        try: os.remove(amenity.image_path)
        except: pass
    db.delete(amenity)
    db.commit()
    return {"message": "Deleted"}
