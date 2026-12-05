"""Run this once to backfill QR codes for confirmed bookings that are missing them."""
from app import create_app
from app.extensions import db
from app.models.booking import Booking
from app.services.booking_service import _generate_qr
import uuid

app = create_app()
with app.app_context():
    bookings = Booking.query.filter_by(status='confirmed').all()
    updated = 0
    for b in bookings:
        if not b.booking_ref:
            b.booking_ref = 'MQ' + uuid.uuid4().hex[:8].upper()
        if not b.qr_code:
            b.qr_code = _generate_qr(b.booking_ref)
            updated += 1
    db.session.commit()
    print(f"Backfilled QR codes for {updated} booking(s).")
