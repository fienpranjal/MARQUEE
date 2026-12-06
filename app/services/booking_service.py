import uuid
import qrcode
import io
import base64
from threading import Thread
from app.extensions import db, mail
from app.models.booking import Booking
from app.models.show import Show
from app.models.payment import Payment
from app.models.seat import Seat
from flask_mail import Message
from flask import current_app

RESCHEDULE_FEE_PER_SEAT = 20


def _generate_qr(data: str) -> str:
    """Return base64-encoded PNG QR code for given data string."""
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return base64.b64encode(buf.getvalue()).decode()


def _send_ticket_email(booking):
    try:
        seats = ', '.join(booking.seat_labels()) or '—'
        base_url = current_app.config.get('BASE_URL', 'http://localhost:5000')
        ticket_url = f"{base_url}/bookings/{booking.id}/ticket"
        qr_src = f"data:image/png;base64,{booking.qr_code}"
        html = f"""
        <div style="font-family:Arial,sans-serif;max-width:520px;margin:0 auto;background:#0a0f1e;color:#e8e0d0;border-radius:12px;overflow:hidden">
          <div style="background:#c9a84c;padding:24px 32px;text-align:center">
            <h1 style="margin:0;font-size:1.6rem;color:#0a0f1e;letter-spacing:2px">MARQUEE</h1>
            <p style="margin:4px 0 0;color:#0a0f1e;font-size:0.85rem">Your ticket is confirmed!</p>
          </div>
          <div style="padding:28px 32px">
            <h2 style="margin:0 0 4px;font-size:1.3rem">{booking.show.movie.title}</h2>
            <p style="color:#9a9080;margin:0 0 20px;font-size:0.9rem">{booking.show.theatre.name} &nbsp;·&nbsp; {booking.show.show_time.strftime('%A, %d %b %Y · %I:%M %p')}</p>
            <table style="width:100%;border-collapse:collapse;margin-bottom:24px">
              <tr>
                <td style="padding:10px 0;border-bottom:1px solid #1e2a3a;color:#9a9080;font-size:0.82rem;text-transform:uppercase;letter-spacing:1px">Booking Ref</td>
                <td style="padding:10px 0;border-bottom:1px solid #1e2a3a;font-weight:700;text-align:right;letter-spacing:2px;color:#c9a84c">{booking.booking_ref}</td>
              </tr>
              <tr>
                <td style="padding:10px 0;border-bottom:1px solid #1e2a3a;color:#9a9080;font-size:0.82rem;text-transform:uppercase;letter-spacing:1px">Seats</td>
                <td style="padding:10px 0;border-bottom:1px solid #1e2a3a;font-weight:700;text-align:right">{seats}</td>
              </tr>
              <tr>
                <td style="padding:10px 0;border-bottom:1px solid #1e2a3a;color:#9a9080;font-size:0.82rem;text-transform:uppercase;letter-spacing:1px">Tickets</td>
                <td style="padding:10px 0;border-bottom:1px solid #1e2a3a;font-weight:700;text-align:right">{booking.seats_booked}</td>
              </tr>
              <tr>
                <td style="padding:10px 0;color:#9a9080;font-size:0.82rem;text-transform:uppercase;letter-spacing:1px">Booking Total</td>
                <td style="padding:10px 0;font-weight:700;text-align:right;color:#c9a84c;font-size:1.1rem">&#8377;{int(booking.total_amount)}</td>
              </tr>
            </table>
            <div style="text-align:center;background:#111827;border-radius:10px;padding:20px;margin-bottom:20px">
              <p style="color:#9a9080;font-size:0.75rem;margin:0 0 12px;text-transform:uppercase;letter-spacing:1px">Scan at entry</p>
              <img src="{qr_src}" style="width:140px;height:140px;border-radius:6px" alt="QR Code">
              <p style="color:#c9a84c;font-size:0.8rem;margin:10px 0 0;letter-spacing:2px;font-weight:700">{booking.booking_ref}</p>
            </div>
            <div style="text-align:center">
              <a href="{ticket_url}" style="background:#c9a84c;color:#0a0f1e;padding:12px 28px;border-radius:8px;text-decoration:none;font-weight:700;font-size:0.9rem">View / Print Ticket →</a>
            </div>
          </div>
          <div style="padding:16px 32px;text-align:center;color:#4a5568;font-size:0.75rem;border-top:1px solid #1e2a3a">
            Please arrive 15 minutes before showtime. This QR code is your entry pass.
          </div>
        </div>
        """
        msg = Message(
            subject=f'🎬 Your Marquee Ticket — {booking.show.movie.title}',
            sender=current_app.config['MAIL_DEFAULT_SENDER'],
            recipients=[booking.user.email],
            html=html
        )
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f'Ticket email failed for booking {booking.id}: {e}')


def _send_ticket_email_in_background(app, booking_id):
    with app.app_context():
        try:
            booking = Booking.query.get(booking_id)
            if booking and booking.status == 'confirmed':
                _send_ticket_email(booking)
        except Exception:
            current_app.logger.exception(
                f'Ticket email task failed for booking {booking_id}'
            )


def _queue_ticket_email(booking_id):
    app = current_app._get_current_object()
    thread = Thread(
        target=_send_ticket_email_in_background,
        args=(app, booking_id),
        daemon=True,
        name=f'ticket-email-{booking_id}'
    )
    try:
        thread.start()
    except RuntimeError:
        current_app.logger.exception(
            f'Could not start ticket email task for booking {booking_id}'
        )


def create_booking(user_id, show_id, seat_ids):
    show = Show.query.get(show_id)
    if not show or not show.is_active:
        return None, 'Show not available.'
    if not seat_ids or len(seat_ids) > 8:
        return None, 'Please select between 1 and 8 seats.'
    if len(set(seat_ids)) != len(seat_ids):
        return None, 'Invalid seat selection.'

    seats = Seat.query.filter(Seat.id.in_(seat_ids), Seat.show_id == show_id).all()
    if len(seats) != len(seat_ids):
        return None, 'Invalid seat selection.'
    if any(s.is_booked for s in seats):
        return None, 'One or more selected seats are already booked.'

    total = int(sum(show.seat_price(s.category) for s in seats))
    booking = Booking(
        user_id=user_id,
        show_id=show_id,
        seats_booked=len(seats),
        total_amount=total,
        status='pending'
    )
    db.session.add(booking)
    db.session.flush()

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
    if not booking or booking.status != 'pending' or not booking.payment:
        return None
    booking.payment.status = 'completed'
    booking.status = 'confirmed'
    # Generate unique ref and QR
    ref = 'MQ' + uuid.uuid4().hex[:8].upper()
    booking.booking_ref = ref
    booking.qr_code = _generate_qr(ref)
    db.session.commit()
    _queue_ticket_email(booking.id)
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
