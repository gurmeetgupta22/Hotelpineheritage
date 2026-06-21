"""
Run this once to seed the database with sample rooms, menu items, and admin user.
Usage: py seed.py
"""
import sys
import os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, init_db, Admin, Room, MenuItem, GalleryImage, Testimonial
from auth import get_password_hash
import json

def seed():
    init_db()
    db = SessionLocal()

    # Create admin
    if not db.query(Admin).first():
        admin = Admin(
            username="admin",
            email="admin@hotelqr.com",
            hashed_password=get_password_hash("admin123")
        )
        db.add(admin)
        print("✅ Admin created: admin / admin123")

    # Create rooms
    if not db.query(Room).first():
        rooms_data = [
            # Floor 1 - Standard
            {"room_number": "101", "floor": 1, "room_type": "Standard", "price_per_night": 1500, "capacity": 2, "is_ac": False, "description": "Cozy standard room with garden view", "amenities": json.dumps(["TV", "WiFi", "Hot Water", "Room Service"])},
            {"room_number": "102", "floor": 1, "room_type": "Standard", "price_per_night": 1500, "capacity": 2, "is_ac": False, "description": "Comfortable room with natural light", "amenities": json.dumps(["TV", "WiFi", "Hot Water"])},
            {"room_number": "103", "floor": 1, "room_type": "Standard AC", "price_per_night": 2000, "capacity": 2, "is_ac": True, "description": "Standard room with air conditioning", "amenities": json.dumps(["AC", "TV", "WiFi", "Hot Water", "Room Service"])},
            {"room_number": "104", "floor": 1, "room_type": "Standard AC", "price_per_night": 2000, "capacity": 3, "is_ac": True, "description": "Spacious AC room for families", "amenities": json.dumps(["AC", "TV", "WiFi", "Hot Water", "Mini Fridge"])},
            # Floor 2 - Deluxe
            {"room_number": "201", "floor": 2, "room_type": "Deluxe", "price_per_night": 3500, "capacity": 2, "is_ac": True, "description": "Premium deluxe room with city view and luxury amenities", "amenities": json.dumps(["AC", "LED TV", "WiFi", "Mini Bar", "Bathtub", "Room Service", "Balcony"])},
            {"room_number": "202", "floor": 2, "room_type": "Deluxe", "price_per_night": 3500, "capacity": 2, "is_ac": True, "description": "Elegant deluxe room with premium furnishings", "amenities": json.dumps(["AC", "LED TV", "WiFi", "Mini Bar", "Bathtub", "Room Service"])},
            {"room_number": "203", "floor": 2, "room_type": "Deluxe Double", "price_per_night": 4200, "capacity": 4, "is_ac": True, "description": "Large deluxe double room perfect for families", "amenities": json.dumps(["AC", "LED TV", "WiFi", "Mini Bar", "Bathtub", "Room Service", "Extra Beds"])},
            # Floor 3 - Suite
            {"room_number": "301", "floor": 3, "room_type": "Suite", "price_per_night": 7500, "capacity": 2, "is_ac": True, "description": "Luxurious suite with panoramic views, lounge area, and premium services", "amenities": json.dumps(["AC", "4K TV", "WiFi", "Mini Bar", "Jacuzzi", "Butler Service", "Balcony", "Lounge", "Complimentary Breakfast"])},
            {"room_number": "302", "floor": 3, "room_type": "Suite", "price_per_night": 7500, "capacity": 2, "is_ac": True, "description": "Premium suite with luxury king bed and spa bath", "amenities": json.dumps(["AC", "4K TV", "WiFi", "Mini Bar", "Spa Bath", "Butler Service", "Balcony", "Complimentary Breakfast"])},
            {"room_number": "303", "floor": 3, "room_type": "Presidential Suite", "price_per_night": 15000, "capacity": 4, "is_ac": True, "description": "The ultimate luxury experience — our Presidential Suite", "amenities": json.dumps(["AC", "4K TV", "WiFi", "Full Bar", "Jacuzzi", "Butler Service", "Private Terrace", "Dining Room", "Complimentary Meals", "Airport Transfer"])},
        ]
        for rd in rooms_data:
            db.add(Room(**rd, images=json.dumps([])))
        print(f"✅ {len(rooms_data)} rooms created")

    # Create menu items
    if not db.query(MenuItem).first():
        menu_items = [
            # Starters
            {"name": "Paneer Tikka", "description": "Marinated cottage cheese cubes grilled in tandoor with aromatic spices", "price": 320, "category": "Starters", "is_veg": True},
            {"name": "Crispy Calamari", "description": "Lightly battered squid rings served with tartar sauce", "price": 380, "category": "Starters", "is_veg": False},
            {"name": "Mushroom Bruschetta", "description": "Toasted sourdough topped with sautéed mushrooms and herbs", "price": 280, "category": "Starters", "is_veg": True},
            {"name": "Chicken Wings", "description": "Spicy buffalo chicken wings with blue cheese dip", "price": 420, "category": "Starters", "is_veg": False},
            {"name": "Veg Spring Rolls", "description": "Crispy spring rolls filled with fresh vegetables and noodles", "price": 240, "category": "Starters", "is_veg": True},
            # Main Course
            {"name": "Dal Makhani", "description": "Slow-cooked black lentils in rich tomato-butter gravy", "price": 340, "category": "Main Course", "is_veg": True},
            {"name": "Butter Chicken", "description": "Tender chicken in velvety tomato cream sauce — a timeless classic", "price": 450, "category": "Main Course", "is_veg": False},
            {"name": "Grilled Sea Bass", "description": "Fresh sea bass with lemon butter and seasonal vegetables", "price": 680, "category": "Main Course", "is_veg": False},
            {"name": "Paneer Butter Masala", "description": "Cottage cheese in rich buttery tomato gravy", "price": 360, "category": "Main Course", "is_veg": True},
            {"name": "Lamb Rogan Josh", "description": "Kashmiri slow-cooked lamb with aromatic whole spices", "price": 580, "category": "Main Course", "is_veg": False},
            {"name": "Veg Biryani", "description": "Fragrant basmati rice cooked with seasonal vegetables and saffron", "price": 320, "category": "Main Course", "is_veg": True},
            # Desserts
            {"name": "Gulab Jamun", "description": "Soft rose-flavored milk dumplings in sugar syrup", "price": 180, "category": "Desserts", "is_veg": True},
            {"name": "Chocolate Lava Cake", "description": "Warm dark chocolate cake with molten center and vanilla ice cream", "price": 280, "category": "Desserts", "is_veg": True},
            {"name": "Mango Panna Cotta", "description": "Silky Italian dessert with fresh Alphonso mango coulis", "price": 240, "category": "Desserts", "is_veg": True},
            {"name": "Rasmalai", "description": "Soft cottage cheese patties in chilled saffron milk", "price": 200, "category": "Desserts", "is_veg": True},
            # Beverages
            {"name": "Fresh Lime Soda", "description": "Refreshing lime with soda, sweet or salted", "price": 120, "category": "Beverages", "is_veg": True},
            {"name": "Mango Lassi", "description": "Thick yogurt blended with fresh Alphonso mangoes", "price": 160, "category": "Beverages", "is_veg": True},
            {"name": "Masala Chai", "description": "Traditional Indian spiced tea with ginger and cardamom", "price": 80, "category": "Beverages", "is_veg": True},
            {"name": "Cold Coffee", "description": "Chilled blended coffee with ice cream", "price": 180, "category": "Beverages", "is_veg": True},
            {"name": "Fresh Fruit Juice", "description": "Seasonal mixed fruit juice, freshly pressed", "price": 140, "category": "Beverages", "is_veg": True},
        ]
        for mi in menu_items:
            db.add(MenuItem(**mi, image_path=None))
        print(f"✅ {len(menu_items)} menu items created")

    # Create testimonials
    if not db.query(Testimonial).first():
        testimonials = [
            {"guest_name": "Priya Sharma", "rating": 5, "comment": "Absolutely stunning hotel! The suite was magnificent and the staff went above and beyond. Will definitely return.", "room_type": "Suite", "is_approved": True},
            {"guest_name": "Rajesh Kumar", "rating": 5, "comment": "The food at the restaurant was exceptional. Butter chicken was the best I've ever had. Great hospitality!", "room_type": "Deluxe", "is_approved": True},
            {"guest_name": "Ananya Patel", "rating": 4, "comment": "Beautiful property with wonderful amenities. The deluxe room was spacious and clean. Highly recommended!", "room_type": "Deluxe", "is_approved": True},
            {"guest_name": "Vikram Mehta", "rating": 5, "comment": "Presidential Suite was an experience of a lifetime. Worth every rupee. The butler service was impeccable.", "room_type": "Presidential Suite", "is_approved": True},
        ]
        for t in testimonials:
            db.add(Testimonial(**t))
        print(f"✅ {len(testimonials)} testimonials created")

    db.commit()
    db.close()
    print("\n🎉 Database seeded successfully!")
    print("🔐 Admin Login — Username: admin | Password: admin123")
    print("🌐 Start server: uvicorn main:app --reload --port 8000")

if __name__ == "__main__":
    seed()
