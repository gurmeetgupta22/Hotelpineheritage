from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db, Attraction
from auth import get_current_admin
from utils.file_handler import save_upload_file, delete_file

router = APIRouter(prefix="/api/attractions", tags=["Attractions"])

@router.get("/")
def get_attractions(db: Session = Depends(get_db)):
    return db.query(Attraction).order_by(Attraction.created_at.desc()).all()

@router.post("/")
async def add_attraction(
    title: str = Form(...),
    description: str = Form(...),
    layout: str = Form("default"),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    path = await save_upload_file(image, "attractions", prefix="attr")
    new_attr = Attraction(
        title=title,
        description=description,
        layout=layout,
        image_path=path
    )
    db.add(new_attr)
    db.commit()
    db.refresh(new_attr)
    return new_attr

@router.delete("/{attraction_id}")
def delete_attraction(
    attraction_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    attr = db.query(Attraction).filter(Attraction.id == attraction_id).first()
    if not attr:
        raise HTTPException(status_code=404, detail="Attraction not found")
    if attr.image_path:
        delete_file(attr.image_path)
    db.delete(attr)
    db.commit()
    return {"message": "Deleted successfully"}
