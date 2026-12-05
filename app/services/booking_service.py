from app.extensions import db
from app.models.booking import Booking
from app.models.show import Show
from app.models.payment import Payment
from app.models.seat import Seat

RESCHEDULE_FEE_PER_SEAT = 20


def create_booking(user_id, show_id, seat_ids):
    show = Show.query.get(show_id)
    if not show or not show.is_active:
        return None, 'Show not available.'

    seats = Seat.query.filter(Seat.id.in_(seat_ids), Seat.show_id == show_id).all()
    if len(seats) != len(seat_ids):
        return None, 'Invalid seat selection.'
    if any(s.is_booked for s in seats):
        return None, 'One or more selected seats are already booked.'

    total = int(show.price * len(seats))
    booking = Booking(user_id=user_id, show_id=show_id, seats_booked=len(seats), total_amount=total)
    db.session.add(booking)
    db.session.flush()  # get booking.id before commit

    for seat in seats:
        seat.is_booked = True
        seat.booking_id = booking.id

    show.available_seats -= len(seats)
    payment = Payment(amount=total, status='pending')
    booking.payment = payment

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

    # free old seats
    old_seats = Seat.query.filter_by(booking_id=booking.id).all()
    for seat in old_seats:
        seat.is_booked = False
        seat.booking_id = None
    old_show.available_seats += booking.seats_booked

    new_show.available_seats -= booking.seats_booked
    fee = RESCHEDULE_FEE_PER_SEAT * booking.seats_booked
    booking.show_id = new_show_id
    booking.total_amount += fee

    if booking.payment:
        booking.payment.amount += fee

    db.session.commit()
    return booking, None
