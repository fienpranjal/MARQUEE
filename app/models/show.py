from app.extensions import db
from datetime import datetime
import math

ROWS = ['A','B','C','D','E','F','G','H','I','J']
SEATS_PER_ROW = 10


class Show(db.Model):
    __tablename__ = 'shows'

    id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=False)
    theatre_id = db.Column(db.Integer, db.ForeignKey('theatres.id'), nullable=False)
    show_time = db.Column(db.DateTime, nullable=False)
    price = db.Column(db.Float, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    bookings = db.relationship('Booking', backref='show', lazy=True)
    seats = db.relationship('Seat', backref='show', lazy=True)

    def generate_seats(self):
        from app.models.seat import Seat
        total = self.available_seats
        rows_needed = math.ceil(total / SEATS_PER_ROW)
        for r in range(rows_needed):
            row_label = ROWS[r] if r < len(ROWS) else str(r + 1)
            seats_in_row = min(SEATS_PER_ROW, total - r * SEATS_PER_ROW)
            for n in range(1, seats_in_row + 1):
                db.session.add(Seat(show_id=self.id, row=row_label, number=n))
        db.session.commit()

    def __repr__(self):
        return f'<Show {self.movie_id} @ {self.show_time}>'
