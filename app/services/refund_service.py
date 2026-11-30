from app.extensions import db
from app.models.booking import Booking
from app.models.cancellation import Cancellation
from app.models.show import Show
from app.services.waitlist_service import notify_waitlist
from datetime import datetime


def process_cancellation(booking_id, reason=''):
    booking = Booking.query.get(booking_id)
    if not booking:
        return None, 'Booking not found.'
    if booking.status == 'cancelled':
        return None, 'Already cancelled.'

    # Refund 80% if cancelled more than 2 hours before show
    show = Show.query.get(booking.show_id)
    hours_left = (show.show_time - datetime.utcnow()).total_seconds() / 3600
    refund_amount = booking.total_amount * 0.8 if hours_left > 2 else 0.0

    booking.status = 'cancelled'
    show.available_seats += booking.seats_booked

    cancellation = Cancellation(
        booking_id=booking_id,
        reason=reason,
        refund_amount=refund_amount,
        refund_status='processed' if refund_amount > 0 else 'not_applicable',
    )

    if booking.payment:
        booking.payment.status = 'refunded' if refund_amount > 0 else booking.payment.status

    db.session.add(cancellation)
    db.session.commit()
    notify_waitlist(show)
    return cancellation, None
