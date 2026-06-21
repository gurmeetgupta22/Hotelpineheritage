from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from database import get_db, GalleryImage, Testimonial
from auth import get_current_admin
from utils.file_handler import save_upload_file, delete_file

router = APIRouter(prefix="/api/gallery", tags=["gallery"])


@router.get("/")
def get_gallery(category: str = None, db: Session = Depends(get_db)):
    q = db.query(GalleryImage)
    if category:
        q = q.filter(GalleryImage.category == category)
    return [{"id": g.id, "title": g.title, "image_path": g.image_path, "category": g.category} for g in q.all()]


@router.post("/")
async def add_image(
    title: str = Form(...),
    category: str = Form("general"),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    path = await save_upload_file(image, "gallery", prefix=title.replace(" ", "_").lower())
    g = GalleryImage(title=title, image_path=path, category=category)
    db.add(g)
    db.commit()
    db.refresh(g)
    return {"id": g.id, "title": g.title, "image_path": g.image_path, "category": g.category}


@router.delete("/{image_id}")
def delete_image(image_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    g = db.query(GalleryImage).filter(GalleryImage.id == image_id).first()
    if not g:
        raise HTTPException(status_code=404, detail="Not found")
    delete_file(g.image_path)
    db.delete(g)
    db.commit()
    return {"message": "Deleted"}


# Testimonials
router2 = APIRouter(prefix="/api/testimonials", tags=["testimonials"])


@router2.get("/")
def get_testimonials(db: Session = Depends(get_db)):
    return [
        {"id": t.id, "guest_name": t.guest_name, "rating": t.rating,
         "comment": t.comment, "room_type": t.room_type, "created_at": t.created_at.isoformat()}
        for t in db.query(Testimonial).filter(Testimonial.is_approved == True).all()
    ]


@router2.post("/")
def add_testimonial(data: dict, db: Session = Depends(get_db)):
    t = Testimonial(
        guest_name=data["guest_name"],
        rating=data.get("rating", 5),
        comment=data["comment"],
        room_type=data.get("room_type"),
        is_approved=True
    )
    db.add(t)
    db.commit()
    return {"message": "Review submitted successfully"}


@router2.get("/all")
def all_testimonials(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return [
        {"id": t.id, "guest_name": t.guest_name, "rating": t.rating,
         "comment": t.comment, "is_approved": t.is_approved, "created_at": t.created_at.isoformat()}
        for t in db.query(Testimonial).all()
    ]


@router2.patch("/{tid}/approve")
def approve(tid: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    t = db.query(Testimonial).filter(Testimonial.id == tid).first()
    if not t:
        raise HTTPException(status_code=404, detail="Not found")
    t.is_approved = not t.is_approved
    db.commit()
    return {"is_approved": t.is_approved}

@router2.delete("/{tid}")
def delete_testimonial(tid: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    t = db.query(Testimonial).filter(Testimonial.id == tid).first()
    if not t:
        raise HTTPException(status_code=404, detail="Not found")
    db.delete(t)
    db.commit()
    return {"message": "Testimonial deleted successfully"}

