from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.services.refund_service import process_cancellation

cancellations_bp = Blueprint('cancellations', __name__)


@cancellations_bp.route('/new/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def new(booking_id):
    from app.models.booking import Booking
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('main.home'))
    if booking.status == 'cancelled':
        flash('Booking already cancelled.', 'warning')
        return redirect(url_for('bookings.detail', booking_id=booking_id))
    if request.method == 'POST':
        reason = request.form.get('reason', '')
        cancellation, error = process_cancellation(booking_id, reason)
        if error:
            flash(error, 'danger')
        else:
            flash('Booking cancelled. Refund initiated.', 'success')
        return redirect(url_for('bookings.detail', booking_id=booking_id))
    return render_template('cancellations/new.html', booking=booking)
