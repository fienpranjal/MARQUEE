from app.extensions import db


class Seat(db.Model):
    __tablename__ = 'seats'

    id = db.Column(db.Integer, primary_key=True)
    show_id = db.Column(db.Integer, db.ForeignKey('shows.id'), nullable=False)
    row = db.Column(db.String(2), nullable=False)       # A, B, C...
    number = db.Column(db.Integer, nullable=False)      # 1, 2, 3...
    is_booked = db.Column(db.Boolean, default=False)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=True)

    def label(self):
        return f'{self.row}{self.number}'

    def __repr__(self):
        return f'<Seat {self.label()} show={self.show_id}>'
