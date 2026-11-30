from app.extensions import db
from datetime import datetime


class WaitList(db.Model):
    __tablename__ = 'waitlist'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    show_id = db.Column(db.Integer, db.ForeignKey('shows.id'), nullable=False)
    seats_needed = db.Column(db.Integer, nullable=False)
    notified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='waitlist_entries')
    show = db.relationship('Show', backref='waitlist_entries')

    def __repr__(self):
        return f'<WaitList user={self.user_id} show={self.show_id} seats={self.seats_needed}>'
