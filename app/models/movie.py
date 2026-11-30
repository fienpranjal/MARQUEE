from app.extensions import db


class Movie(db.Model):
    __tablename__ = 'movies'

    id = db.Column(db.Integer, primary_key=True)
    tmdb_id = db.Column(db.Integer, unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    overview = db.Column(db.Text)
    poster_path = db.Column(db.String(300))
    release_date = db.Column(db.String(20))
    genre = db.Column(db.String(100))
    language = db.Column(db.String(50))
    rating = db.Column(db.Float)
    duration_minutes = db.Column(db.Integer)
    is_active = db.Column(db.Boolean, default=True)

    shows = db.relationship('Show', backref='movie', lazy=True)

    def __repr__(self):
        return f'<Movie {self.title}>'
