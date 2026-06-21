import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
import os

EXPORTS_DIR = "exports"
os.makedirs(EXPORTS_DIR, exist_ok=True)


def generate_bookings_excel(bookings):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bookings"

    # Header style
    header_font = Font(bold=True, color="FFFFFF", size=12)
    header_fill = PatternFill("solid", fgColor="1A1A2E")
    center = Alignment(horizontal="center", vertical="center")
    thin = Side(style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    headers = [
        "Booking Ref", "Guest Name", "Mobile", "Email", "Room No",
        "Room Type", "Check-In", "Check-Out", "Guests", "State",
        "ID Proof", "Total (₹)", "Status", "Payment", "Booked At"
    ]

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center
        cell.border = border
        ws.column_dimensions[get_column_letter(col)].width = 18

    alt_fill = PatternFill("solid", fgColor="F0F4FF")
    for row_idx, booking in enumerate(bookings, 2):
        fill = alt_fill if row_idx % 2 == 0 else PatternFill("solid", fgColor="FFFFFF")
        row_data = [
            booking.booking_ref,
            booking.full_name,
            booking.mobile,
            booking.email or "-",
            booking.room.room_number if booking.room else "-",
            booking.room.room_type if booking.room else "-",
            booking.check_in.strftime("%d-%m-%Y") if booking.check_in else "-",
            booking.check_out.strftime("%d-%m-%Y") if booking.check_out else "-",
            booking.num_guests,
            booking.state,
            booking.id_proof_type,
            f"₹{booking.total_amount:,.0f}",
            booking.status.upper(),
            booking.payment_status.upper(),
            booking.created_at.strftime("%d-%m-%Y %H:%M") if booking.created_at else "-",
        ]
        for col, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col, value=value)
            cell.alignment = center
            cell.border = border
            cell.fill = fill

    ws.row_dimensions[1].height = 30
    filename = f"{EXPORTS_DIR}/bookings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(filename)
    return filename
