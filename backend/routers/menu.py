from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db, MenuItem
from auth import get_current_admin
from utils.file_handler import save_upload_file, delete_file

router = APIRouter(prefix="/api/menu", tags=["menu"])

CATEGORIES = ["Starters", "Main Course", "Desserts", "Beverages", "Specials"]


def item_to_dict(item: MenuItem):
    return {
        "id": item.id,
        "name": item.name,
        "description": item.description,
        "price": item.price,
        "category": item.category,
        "image_path": item.image_path,
        "is_available": item.is_available,
        "is_veg": item.is_veg,
        "created_at": item.created_at.isoformat() if item.created_at else None,
    }


@router.get("/")
def get_menu(
    category: Optional[str] = None,
    available_only: bool = True,
    db: Session = Depends(get_db)
):
    query = db.query(MenuItem)
    if category:
        query = query.filter(MenuItem.category == category)
    if available_only:
        query = query.filter(MenuItem.is_available == True)
    return [item_to_dict(i) for i in query.order_by(MenuItem.category, MenuItem.name).all()]


@router.get("/all")
def get_all_menu(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return [item_to_dict(i) for i in db.query(MenuItem).order_by(MenuItem.category).all()]


@router.post("/")
async def create_item(
    name: str = Form(...),
    description: str = Form(""),
    price: float = Form(...),
    category: str = Form(...),
    is_veg: bool = Form(True),
    image: UploadFile = File(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    image_path = None
    if image and image.filename:
        image_path = await save_upload_file(image, "menu", prefix=name.replace(" ", "_").lower())

    item = MenuItem(
        name=name,
        description=description,
        price=price,
        category=category,
        is_veg=is_veg,
        image_path=image_path
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item_to_dict(item)


@router.put("/{item_id}")
async def update_item(
    item_id: int,
    name: str = Form(...),
    description: str = Form(""),
    price: float = Form(...),
    category: str = Form(...),
    is_veg: bool = Form(True),
    is_available: bool = Form(True),
    image: UploadFile = File(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if image and image.filename:
        delete_file(item.image_path)
        item.image_path = await save_upload_file(image, "menu", prefix=name.replace(" ", "_").lower())

    item.name = name
    item.description = description
    item.price = price
    item.category = category
    item.is_veg = is_veg
    item.is_available = is_available
    db.commit()
    return item_to_dict(item)


@router.patch("/{item_id}/toggle")
def toggle_item(item_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.is_available = not item.is_available
    db.commit()
    return {"is_available": item.is_available}


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    delete_file(item.image_path)
    db.delete(item)
    db.commit()
    return {"message": "Item deleted"}
