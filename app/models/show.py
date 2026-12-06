from app.extensions import db
from datetime import datetime
import math
import json

ROWS = ['A','B','C','D','E','F','G','H','I','J']
SEATS_PER_ROW = 10

# Row split: top rows = premium_recliner, middle = prime, bottom = classic
# e.g. 10 rows → A-B premium_recliner, C-F prime, G-J classic
CATEGORY_SPLITS = {
    'premium_recliner': 0.2,  # top 20% of rows
    'prime': 0.4,             # next 40%
    'classic': 0.4,           # remaining 40%
}


class Show(db.Model):
    __tablename__ = 'shows'

    id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=False)
    theatre_id = db.Column(db.Integer, db.ForeignKey('theatres.id'), nullable=False)
    show_time = db.Column(db.DateTime, nullable=False)
    price = db.Column(db.Float, nullable=False)          # classic (base) price
    price_prime = db.Column(db.Float, nullable=True)     # prime price
    price_premium = db.Column(db.Float, nullable=True)   # premium recliner price
    available_seats = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    bookings = db.relationship('Booking', backref='show', lazy=True)
    seats = db.relationship('Seat', backref='show', lazy=True)

    def seat_price(self, category):
        """Return the price for a given seat category."""
        if category == 'premium_recliner':
            return self.price_premium or self.price * 2
        if category == 'prime':
            return self.price_prime or self.price * 1.5
        return self.price  # classic or None/unknown

    def generate_seats(self):
        from app.models.seat import Seat
        total = self.available_seats
        rows_needed = math.ceil(total / SEATS_PER_ROW)
        premium_rows = max(1, round(rows_needed * CATEGORY_SPLITS['premium_recliner']))
        prime_rows   = max(1, round(rows_needed * CATEGORY_SPLITS['prime']))
        # rows are generated front-to-back (A = closest to screen)
        # premium_recliner = last rows (furthest back, recliners)
        # prime = middle rows
        # classic = front rows
        classic_rows = rows_needed - prime_rows - premium_rows
        classic_rows = max(1, classic_rows)

        def cat_for_row(r_idx):
            if r_idx < classic_rows:
                return 'classic'
            elif r_idx < classic_rows + prime_rows:
                return 'prime'
            return 'premium_recliner'

        for r in range(rows_needed):
            row_label = ROWS[r] if r < len(ROWS) else str(r + 1)
            seats_in_row = min(SEATS_PER_ROW, total - r * SEATS_PER_ROW)
            category = cat_for_row(r)
            for n in range(1, seats_in_row + 1):
                db.session.add(Seat(show_id=self.id, row=row_label, number=n, category=category))
        db.session.commit()

    def __repr__(self):
        return f'<Show {self.movie_id} @ {self.show_time}>'
