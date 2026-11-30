from app.extensions import db
from datetime import datetime


class Cancellation(db.Model):
    __tablename__ = 'cancellations'

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    reason = db.Column(db.Text)
    refund_amount = db.Column(db.Float, default=0.0)
    refund_status = db.Column(db.String(20), default='pending')  # pending, processed, failed
    cancelled_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Cancellation {self.id} for Booking {self.booking_id}>'
