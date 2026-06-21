# Hotel Grand Lumiere — Hotel & Restaurant Management System

A modern, responsive guest hospitality portal and admin management system built with **FastAPI** (Python) and **Vanilla HTML5/CSS3/JavaScript**. This application bridges the physical hotel experience with digital convenience by enabling guest interaction through scan-to-order menu cards and room pages, coupled with a full back-office control panel.

---

## 🌟 Key Features

### 👤 Guest Experience Portal
- **Interactive Room Directory:** View detailed room specifications, pricing, floor levels, A/C status, capacity, and luxury amenities.
- **Digital Dining Menu:** Filter items by category (Starters, Main Course, Desserts, Beverages) and dietary preference (Veg / Non-Veg).
- **Amenities & Attractions:** Browse general hotel amenities and check curated local attractions.
- **Integrated Room Booking:** Direct booking request form for rooms including guest info, check-in/check-out dates, and ID proof upload.
- **Look up & Cancel Bookings:** View historical bookings using mobile numbers and request cancellation.
- **Guest Testimonials:** Read approved reviews and submit feedback directly from the portal.

### ⚙️ Admin Management Panel
- **Comprehensive Statistics Dashboard:** Real-time stats showing total bookings, confirmed bookings, pending requests, total revenue, occupied rooms, and room availability.
- **Room Management:** Complete CRUD interface to add, edit, or delete rooms, upload room gallery images, and toggle room availability.
- **dining Menu Management:** Add, edit, or remove menu items, set prices, assign categories, and update item availability.
- **Booking Tracker:** View guest details, check-in/check-out schedules, verify uploaded guest ID proofs, and manage booking status (Pending, Confirmed, Rejected, Checked Out).
- **Import/Export Engine:** Export booking lists to Excel spreadsheets or import room lists for quick setup.
- **Amenities & Attractions Manager:** Customize the list of local attractions and hotel amenities dynamically.
- **General Settings:** Control global system parameters and key-value store configurations.

---

## 🛠️ Tech Stack

### Backend
- **Framework:** [FastAPI](https://fastapi.tiangolo.com/) (Asynchronous python web framework)
- **Database Engine:** SQLite (Relational DB)
- **ORM:** [SQLAlchemy](https://www.sqlalchemy.org/) (Object Relational Mapper)
- **Data & QR Export:** `openpyxl`, `pandas` (Excel handling) & `qrcode` (QR Code PNG generation)
- **Authentication:** `python-jose` (JWT tokens) and `bcrypt` (password hashing)
- **Server:** `uvicorn` (ASGI server)

### Frontend
- **Structure:** Vanilla HTML5 Semantic Elements
- **Styling:** Custom modern CSS3 (featuring HSL palettes, glassmorphism, responsive flexboxes/grids, and animations)
- **Logic:** Vanilla ES6 JavaScript (using the Fetch API to communicate with backend REST endpoints)

---

## 📂 Project Structure

```text
HotelQr/
├── start.ps1               # PowerShell startup script (Auto-seeds & runs the project)
├── backend/                # Python FastAPI Backend
│   ├── main.py             # App entry point, mounts static routes & routes middlewares
│   ├── database.py         # SQLAlchemy Engine, Session, and DB Models definitions
│   ├── auth.py             # JWT token handling & password encryption utilities
│   ├── seed.py             # Database initialization and sample data seeder
│   ├── requirements.txt    # Python dependencies listing
│   ├── hotel.db            # SQLite database file (generated automatically)
│   ├── routers/            # API Route groups
│   │   ├── admin.py        # Authentication & admin stats routes
│   │   ├── amenities.py    # CRUD routes for hotel amenities
│   │   ├── attractions.py  # CRUD routes for local attractions
│   │   ├── bookings.py     # Booking logic, status updates, auto-checkout & Excel export
│   │   ├── gallery.py      # Image gallery paths & routes
│   │   ├── menu.py         # Dining menu CRUD routes
│   │   ├── qr.py           # Menu & Room QR Code generator routes
│   │   ├── rooms.py        # Room directory CRUD routes
│   │   └── settings.py     # Global app config settings
│   ├── utils/              # Utility helpers
│   │   ├── excel.py        # Excel exports generator
│   │   └── file_handler.py # Profile photo & document upload managers
│   └── uploads/            # Guest uploaded files & room images (generated dynamically)
└── frontend/               # Front-End Pages (Served statically by FastAPI)
    ├── index.html          # Main Guest Hub (Homepage)
    ├── rooms.html          # Guest room catalog
    ├── menu.html           # Guest digital menu
    ├── attractions.html    # Guest local attractions guide
    ├── gallery.html        # Guest hotel gallery
    ├── booking-confirm.html# Guest booking confirmation template
    ├── css/                # Page stylesheets (styles.css, admin.css, dashboard.css)
    └── admin/              # Back-Office Admin Pages
        ├── login.html      # Authentication portal
        ├── dashboard.html  # Quick stats & navigation hub
        ├── rooms.html      # Manage rooms
        ├── menu.html       # Manage menu items
        ├── bookings.html   # Manage guest bookings & ID verifications
        ├── gallery.html    # Edit photos/attractions
        ├── amenities.html  # Edit hotel amenities list
        └── reviews.html    # Moderate and approve guest reviews
```

---

## 🗄️ Database Schema

The SQLite database (`hotel.db`) is automatically initialized and structure-mapped using SQLAlchemy models. The primary tables include:

| Model | Table Name | Purpose | Primary Fields |
| :--- | :--- | :--- | :--- |
| **Admin** | `admins` | Dashboard admin users credentials | `id`, `username`, `email`, `hashed_password` |
| **Room** | `rooms` | Detailed hotel room directory | `id`, `room_number`, `floor`, `room_type`, `price_per_night`, `capacity`, `is_ac`, `is_available` |
| **Booking** | `bookings` | Customer bookings & check-in info | `id`, `booking_ref`, `room_id`, `full_name`, `mobile`, `email`, `check_in`, `check_out`, `status`, `total_amount` |
| **MenuItem** | `menu_items` | Dishes and drinks in the menu | `id`, `name`, `description`, `price`, `category`, `is_available`, `is_veg` |
| **Attraction** | `attractions` | Guided points of interest | `id`, `title`, `description`, `image_path` |
| **Amenity** | `amenities` | Hotel facilities (Pool, Spa, Gym) | `id`, `title`, `description`, `image_path` |
| **Testimonial** | `testimonials` | Guest reviews and ratings | `id`, `guest_name`, `rating`, `comment`, `is_approved` |

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have **Python 3.10+** installed on your machine.

### 2. Quick Start (Windows)
Run the startup script from the project root using PowerShell:
```powershell
./start.ps1
```
This script will:
1. Verify if the database file (`hotel.db`) exists.
2. If not, it automatically runs `py seed.py` to create the schema and populate it with sample rooms, dishes, and admin configurations.
3. Start the FastAPI backend server using Uvicorn on `http://localhost:8000`.

### 3. Manual Start (All Operating Systems)
If you prefer to start the servers manually:

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install the necessary python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Initialize and seed the database:
   ```bash
   python seed.py
   ```
4. Start the Uvicorn production-ready server:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

---

## 🔑 Access Points & Credentials

### Access Links
- **Guest Portal Homepage:** [http://localhost:8000/](http://localhost:8000/)
- **In-Room Dining Menu:** [http://localhost:8000/static/menu.html](http://localhost:8000/static/menu.html)
- **Room Listings & Booking:** [http://localhost:8000/static/rooms.html](http://localhost:8000/static/rooms.html)
- **Admin Login Portal:** [http://localhost:8000/admin/login.html](http://localhost:8000/admin/login.html)
- **FastAPI Interactive Swagger Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)

### Default Admin Credentials
> [!IMPORTANT]
> The default admin login credentials generated by the seeding script are:
> - **Username:** `admin`
> - **Password:** `admin123`

---

## 🗺️ API Documentation

The backend exposes fully-interactive documentation using Swagger. Once the backend is running, open [http://localhost:8000/docs](http://localhost:8000/docs) to test API endpoints, inspect request-response structures, and view authorization flows.
