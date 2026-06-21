from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import get_db, Admin
from auth import verify_password, get_password_hash, create_access_token, get_current_admin
from pydantic import BaseModel

router = APIRouter(prefix="/api/admin", tags=["admin"])


class AdminCreate(BaseModel):
    username: str
    email: str
    password: str


@router.post("/setup")
def setup_admin(data: AdminCreate, db: Session = Depends(get_db)):
    existing = db.query(Admin).first()
    if existing:
        raise HTTPException(status_code=400, detail="Admin already exists")
    admin = Admin(
        username=data.username,
        email=data.email,
        hashed_password=get_password_hash(data.password)
    )
    db.add(admin)
    db.commit()
    return {"message": "Admin created successfully"}


@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.username == form_data.username).first()
    if not admin or not verify_password(form_data.password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    token = create_access_token({"sub": admin.username})
    return {"access_token": token, "token_type": "bearer", "username": admin.username}


@router.get("/me")
def get_me(current_admin: Admin = Depends(get_current_admin)):
    return {"username": current_admin.username, "email": current_admin.email}


@router.put("/change-password")
def change_password(
    data: dict,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    if not verify_password(data.get("old_password", ""), current_admin.hashed_password):
        raise HTTPException(status_code=400, detail="Old password incorrect")
    current_admin.hashed_password = get_password_hash(data["new_password"])
    db.commit()
    return {"message": "Password changed"}
