from app.extensions import db
from app.models.booking import Booking
from app.models.show import Show
from app.models.payment import Payment

RESCHEDULE_FEE_PER_SEAT = 20


def create_booking(user_id, show_id, seats):
    show = Show.query.get(show_id)
    if not show or not show.is_active:
        return None, 'Show not available.'
    if show.available_seats < seats:
        return None, f'Only {show.available_seats} seats available.'

    total = int(show.price * seats)
    booking = Booking(user_id=user_id, show_id=show_id, seats_booked=seats, total_amount=total)
    show.available_seats -= seats

    payment = Payment(amount=total, status='pending')
    booking.payment = payment

    db.session.add(booking)
    db.session.commit()
    return booking, None


def confirm_payment(booking_id):
    booking = Booking.query.get(booking_id)
    if not booking:
        return None
    booking.payment.status = 'completed'
    db.session.commit()
    return booking


def reschedule_booking(booking_id, new_show_id):
    booking = Booking.query.get(booking_id)
    if not booking or booking.status != 'confirmed':
        return None, 'Booking not found or not confirmed.'

    new_show = Show.query.get(new_show_id)
    if not new_show or not new_show.is_active:
        return None, 'Selected show is not available.'
    if new_show.available_seats < booking.seats_booked:
        return None, f'Only {new_show.available_seats} seats available in selected show.'

    old_show = Show.query.get(booking.show_id)
    old_show.available_seats += booking.seats_booked
    new_show.available_seats -= booking.seats_booked

    fee = RESCHEDULE_FEE_PER_SEAT * booking.seats_booked
    booking.show_id = new_show_id
    booking.total_amount += fee

    if booking.payment:
        booking.payment.amount += fee

    db.session.commit()
    return booking, None
