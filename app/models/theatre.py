from app.extensions import db


class Theatre(db.Model):
    __tablename__ = 'theatres'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(250), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    total_seats = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    shows = db.relationship('Show', backref='theatre', lazy=True)

    def __repr__(self):
        return f'<Theatre {self.name}>'
