from app.extensions import db
from datetime import datetime
import uuid


class Booking(db.Model):
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    show_id = db.Column(db.Integer, db.ForeignKey('shows.id'), nullable=False)
    seats_booked = db.Column(db.Integer, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, cancelled
    booked_at = db.Column(db.DateTime, default=datetime.utcnow)
    booking_ref = db.Column(db.String(20), unique=True, nullable=True)
    qr_code = db.Column(db.Text, nullable=True)  # base64 PNG

    payment = db.relationship('Payment', backref='booking', uselist=False)
    cancellation = db.relationship('Cancellation', backref='booking', uselist=False)

    def seat_labels(self):
        from app.models.seat import Seat
        seats = Seat.query.filter_by(booking_id=self.id).order_by(Seat.row, Seat.number).all()
        return [s.label() for s in seats]

    def __repr__(self):
        return f'<Booking {self.id} by User {self.user_id}>'
