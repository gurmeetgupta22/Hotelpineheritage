from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

DATABASE_URL = "sqlite:///./hotel.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Room(Base):
    __tablename__ = "rooms"
    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String, unique=True, index=True)
    floor = Column(Integer)
    room_type = Column(String)  # Standard, Deluxe, Suite
    price_per_night = Column(Float)
    capacity = Column(Integer)
    is_ac = Column(Boolean, default=True)
    is_available = Column(Boolean, default=True)
    description = Column(Text)
    amenities = Column(Text)  # JSON string
    images = Column(Text)     # JSON string of image paths
    created_at = Column(DateTime, default=datetime.utcnow)
    bookings = relationship("Booking", back_populates="room")


class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    booking_ref = Column(String, unique=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    full_name = Column(String)
    mobile = Column(String)
    email = Column(String, nullable=True)
    state = Column(String)
    address = Column(Text)
    id_proof_type = Column(String)
    id_proof_path = Column(String, nullable=True)
    check_in = Column(DateTime)
    check_out = Column(DateTime)
    num_guests = Column(Integer)
    total_amount = Column(Float)
    status = Column(String, default="pending")  # pending, confirmed, rejected, checked_out
    payment_status = Column(String, default="unpaid")
    created_at = Column(DateTime, default=datetime.utcnow)
    room = relationship("Room", back_populates="bookings")


class MenuItem(Base):
    __tablename__ = "menu_items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(Text)
    price = Column(Float)
    category = Column(String)  # Starters, Main Course, Desserts, Beverages
    image_path = Column(String, nullable=True)
    is_available = Column(Boolean, default=True)
    is_veg = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class GalleryImage(Base):
    __tablename__ = "gallery"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    image_path = Column(String)
    category = Column(String, default="general")
    created_at = Column(DateTime, default=datetime.utcnow)


class Testimonial(Base):
    __tablename__ = "testimonials"
    id = Column(Integer, primary_key=True, index=True)
    guest_name = Column(String)
    rating = Column(Integer)
    comment = Column(Text)
    room_type = Column(String, nullable=True)
    is_approved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Settings(Base):
    __tablename__ = "settings"
    key = Column(String, primary_key=True, index=True)
    value = Column(String)

class Attraction(Base):
    __tablename__ = "attractions"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(Text)
    image_path = Column(String)
    layout = Column(String, default="default")
    created_at = Column(DateTime, default=datetime.utcnow)

class Amenity(Base):
    __tablename__ = "amenities"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(Text)
    image_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
