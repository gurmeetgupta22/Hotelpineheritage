from fastapi import APIRouter
from fastapi.responses import FileResponse, Response
import qrcode
import qrcode.image.pil
from io import BytesIO
import os

router = APIRouter(prefix="/api/qr", tags=["qr"])

QR_DIR = "qrcodes"
os.makedirs(QR_DIR, exist_ok=True)


@router.get("/menu")
def get_menu_qr(base_url: str = "http://localhost:8000"):
    menu_url = f"{base_url}/menu.html"
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(menu_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1A1A2E", back_color="white")

    qr_path = os.path.join(QR_DIR, "menu_qr.png")
    img.save(qr_path)
    return FileResponse(qr_path, media_type="image/png")


@router.get("/menu/inline")
def get_menu_qr_inline(base_url: str = "http://localhost:8000"):
    menu_url = f"{base_url}/menu.html"
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(menu_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1A1A2E", back_color="white")

    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return Response(content=buf.read(), media_type="image/png")
