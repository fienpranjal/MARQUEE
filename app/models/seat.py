from app.extensions import db

# classic = cheapest, prime = mid, premium_recliner = most expensive
SEAT_CATEGORIES = ['classic', 'prime', 'premium_recliner']


class Seat(db.Model):
    __tablename__ = 'seats'

    id = db.Column(db.Integer, primary_key=True)
    show_id = db.Column(db.Integer, db.ForeignKey('shows.id'), nullable=False)
    row = db.Column(db.String(2), nullable=False)
    number = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(20), nullable=False, default='classic')  # classic | prime | premium_recliner
    is_booked = db.Column(db.Boolean, default=False)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=True)

    def label(self):
        return f'{self.row}{self.number}'

    def __repr__(self):
        return f'<Seat {self.label()} [{self.category}] show={self.show_id}>'
