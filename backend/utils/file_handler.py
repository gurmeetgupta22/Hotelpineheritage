import os
import shutil
import uuid
from datetime import datetime

UPLOAD_DIR = "uploads"
os.makedirs(f"{UPLOAD_DIR}/rooms", exist_ok=True)
os.makedirs(f"{UPLOAD_DIR}/menu", exist_ok=True)
os.makedirs(f"{UPLOAD_DIR}/gallery", exist_ok=True)
os.makedirs(f"{UPLOAD_DIR}/id_proofs", exist_ok=True)
os.makedirs("exports", exist_ok=True)
os.makedirs("qrcodes", exist_ok=True)

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
ALLOWED_DOC_TYPES = {"image/jpeg", "image/png", "application/pdf"}


async def save_upload_file(upload_file, folder: str, prefix: str = "") -> str:
    ext = os.path.splitext(upload_file.filename)[1].lower()
    filename = f"{prefix}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}{ext}"
    folder_path = os.path.join(UPLOAD_DIR, folder)
    os.makedirs(folder_path, exist_ok=True)
    path = os.path.join(folder_path, filename)
    with open(path, "wb") as f:
        content = await upload_file.read()
        f.write(content)
    return path


def delete_file(path: str):
    if path and os.path.exists(path):
        os.remove(path)
