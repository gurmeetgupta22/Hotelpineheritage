from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from database import get_db, Settings
from auth import get_current_admin
from utils.file_handler import save_upload_file
import os

router = APIRouter(prefix="/api/settings", tags=["settings"])

@router.get("/{key}")
def get_setting(key: str, db: Session = Depends(get_db)):
    setting = db.query(Settings).filter(Settings.key == key).first()
    if not setting:
        return {"key": key, "value": None}
    return {"key": setting.key, "value": setting.value}

@router.post("/")
def set_setting(data: dict, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    key = data.get("key")
    value = data.get("value")
    setting = db.query(Settings).filter(Settings.key == key).first()
    if setting:
        setting.value = value
    else:
        setting = Settings(key=key, value=value)
        db.add(setting)
    db.commit()
    return {"key": setting.key, "value": setting.value}

@router.post("/hero-image")
async def upload_hero_image(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    path = await save_upload_file(image, "hero", prefix="hero_bg")
    setting = db.query(Settings).filter(Settings.key == "hero_image_path").first()
    if setting:
        setting.value = path
    else:
        setting = Settings(key="hero_image_path", value=path)
        db.add(setting)
    db.commit()
    return {"key": setting.key, "value": setting.value}

@router.post("/about-image")
async def upload_about_image(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    path = await save_upload_file(image, "about", prefix="about_img")
    setting = db.query(Settings).filter(Settings.key == "about_image_path").first()
    if setting:
        setting.value = path
    else:
        setting = Settings(key="about_image_path", value=path)
        db.add(setting)
    db.commit()
    return {"key": setting.key, "value": setting.value}

