from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.services.booking_service import create_booking, reschedule_booking
from app.services.waitlist_service import add_to_waitlist

bookings_bp = Blueprint('bookings', __name__)


@bookings_bp.route('/new/<int:show_id>', methods=['GET', 'POST'])
@login_required
def new(show_id):
    from app.models.show import Show
    show = Show.query.get_or_404(show_id)
    if request.method == 'POST':
        seats = int(request.form.get('seats', 1))
        if request.form.get('join_waitlist'):
            add_to_waitlist(current_user.id, show_id, seats)
            flash(f'You\'re on the waitlist for {seats} seat(s). We\'ll email you when seats become available.', 'info')
            return redirect(url_for('movies.detail', movie_id=show.movie_id))
        booking, error = create_booking(current_user.id, show_id, seats)
        if error:
            flash(error, 'danger')
            return redirect(url_for('bookings.new', show_id=show_id))
        return redirect(url_for('bookings.detail', booking_id=booking.id))
    return render_template('bookings/new.html', show=show)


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
    movie_id = booking.show.movie_id
    available_shows = Show.query.filter(
        Show.movie_id == movie_id,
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
    reschedule_fee = 20 * booking.seats_booked
    return render_template('bookings/reschedule.html', booking=booking, available_shows=available_shows, reschedule_fee=reschedule_fee)

@bookings_bp.route('/my')
@login_required
def my_bookings():
    from app.models.booking import Booking
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booked_at.desc()).all()
    return render_template('bookings/my_bookings.html', bookings=bookings)
