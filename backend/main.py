from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from database import init_db
from routers import admin, rooms, bookings, menu, gallery, qr, settings, attractions, amenities

app = FastAPI(
    title="Hotel & Restaurant Management API",
    description="Complete hotel and restaurant management system",
    version="1.0.0"
)

# CORS – allow frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(admin.router)
app.include_router(rooms.router)
app.include_router(bookings.router)
app.include_router(menu.router)
app.include_router(gallery.router)
app.include_router(gallery.router2)
app.include_router(qr.router)
app.include_router(settings.router)
app.include_router(attractions.router)
app.include_router(amenities.router)

# Serve uploaded files
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/exports", StaticFiles(directory="exports"), name="exports")
app.mount("/qrcodes", StaticFiles(directory="qrcodes"), name="qrcodes")

# Serve the entire frontend folder as static site
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def serve_index():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

    @app.get("/{page}.html", include_in_schema=False)
    def serve_page(page: str):
        path = os.path.join(FRONTEND_DIR, f"{page}.html")
        if os.path.exists(path):
            return FileResponse(path)
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

    # Serve admin sub-pages
    @app.get("/admin/{page}", include_in_schema=False)
    def serve_admin_page(page: str):
        path = os.path.join(FRONTEND_DIR, "admin", page)
        if os.path.exists(path):
            return FileResponse(path)
        return FileResponse(os.path.join(FRONTEND_DIR, "admin", "login.html"))


@app.on_event("startup")
def startup():
    init_db()
    print("[OK] Database initialized")
    print("[OK] Hotel & Restaurant Management API running!")
    print("[OK] Docs: http://localhost:8000/docs")


@app.get("/api/health")
def health():
    return {"status": "ok", "message": "Hotel API is running"}
