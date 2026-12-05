from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.services.booking_service import create_booking, reschedule_booking, confirm_payment
from app.services.waitlist_service import add_to_waitlist

bookings_bp = Blueprint('bookings', __name__)


@bookings_bp.route('/new/<int:show_id>', methods=['GET', 'POST'])
@login_required
def new(show_id):
    from app.models.show import Show
    from app.models.seat import Seat
    show = Show.query.get_or_404(show_id)
    seats = Seat.query.filter_by(show_id=show_id).order_by(Seat.row, Seat.number).all()

    # group seats by row
    rows = {}
    for seat in seats:
        rows.setdefault(seat.row, []).append(seat)

    if request.method == 'POST':
        seat_ids = request.form.getlist('seat_ids')
        if request.form.get('join_waitlist'):
            try:
                seats_needed = int(request.form.get('seats_needed', 1))
            except ValueError:
                seats_needed = 1
            seats_needed = max(1, min(seats_needed, 8))
            add_to_waitlist(current_user.id, show_id, seats_needed)
            flash(f'You\'re on the waitlist. We\'ll email you when seats become available.', 'info')
            return redirect(url_for('movies.detail', movie_id=show.movie_id))
        if not seat_ids:
            flash('Please select at least one seat.', 'danger')
            return redirect(url_for('bookings.new', show_id=show_id))
        try:
            seat_ids = [int(i) for i in seat_ids]
        except ValueError:
            flash('Invalid seat selection.', 'danger')
            return redirect(url_for('bookings.new', show_id=show_id))
        booking, error = create_booking(current_user.id, show_id, seat_ids)
        if error:
            flash(error, 'danger')
            return redirect(url_for('bookings.new', show_id=show_id))
        return redirect(url_for('bookings.payment', booking_id=booking.id))
    return render_template('bookings/new.html', show=show, rows=rows)


@bookings_bp.route('/<int:booking_id>/payment', methods=['GET', 'POST'])
@login_required
def payment(booking_id):
    from app.models.booking import Booking
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        return redirect(url_for('main.home'))
    if booking.status != 'pending' or not booking.payment or booking.payment.status != 'pending':
        return redirect(url_for('bookings.detail', booking_id=booking_id))
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'pay':
            confirmed_booking = confirm_payment(booking_id)
            if not confirmed_booking:
                flash('This booking is no longer awaiting payment.', 'warning')
                return redirect(url_for('bookings.detail', booking_id=booking_id))
            flash('Demo payment confirmed. Your booking is confirmed.', 'success')
            return redirect(url_for('bookings.detail', booking_id=booking_id))
        else:
            # User cancelled payment — restore seats
            booking.status = 'cancelled'
            booking.payment.status = 'failed'
            booking.show.available_seats += booking.seats_booked
            db.session.commit()
            flash('Payment cancelled. Booking was not confirmed.', 'warning')
            return redirect(url_for('movies.detail', movie_id=booking.show.movie_id))
    return render_template('bookings/payment.html', booking=booking)


@bookings_bp.route('/<int:booking_id>')
@login_required
def detail(booking_id):
    from app.models.booking import Booking
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.home'))
    return render_template('bookings/detail.html', booking=booking)


@bookings_bp.route('/<int:booking_id>/reschedule', methods=['GET', 'POST'])
@login_required
def reschedule(booking_id):
    from app.models.booking import Booking
    from app.models.show import Show
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.home'))
    if booking.status != 'confirmed':
        flash('Only confirmed bookings can be rescheduled.', 'warning')
        return redirect(url_for('bookings.detail', booking_id=booking_id))
    available_shows = Show.query.filter(
        Show.movie_id == booking.show.movie_id,
        Show.id != booking.show_id,
        Show.is_active == True,
        Show.available_seats >= booking.seats_booked
    ).all()
    if request.method == 'POST':
        new_show_id = int(request.form.get('new_show_id'))
        updated_booking, error = reschedule_booking(booking_id, new_show_id)
        if error:
            flash(error, 'danger')
        else:
            flash(f'Booking rescheduled. ₹{20 * updated_booking.seats_booked} rescheduling fee charged.', 'success')
        return redirect(url_for('bookings.detail', booking_id=booking_id))
    return render_template('bookings/reschedule.html', booking=booking, available_shows=available_shows, reschedule_fee=20 * booking.seats_booked)


@bookings_bp.route('/<int:booking_id>/ticket')
@login_required
def ticket(booking_id):
    from app.models.booking import Booking
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.home'))
    if booking.status != 'confirmed' or not booking.booking_ref:
        flash('Ticket not available.', 'warning')
        return redirect(url_for('bookings.detail', booking_id=booking_id))
    return render_template('bookings/ticket.html', booking=booking)


@bookings_bp.route('/my')
@login_required
def my_bookings():
    from app.models.booking import Booking
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booked_at.desc()).all()
    return render_template('bookings/my_bookings.html', bookings=bookings)
