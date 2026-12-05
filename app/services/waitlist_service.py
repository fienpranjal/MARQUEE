from app.extensions import db, mail
from app.models.waitlist import WaitList
from flask_mail import Message
from flask import current_app


def add_to_waitlist(user_id, show_id, seats_needed):
    existing = WaitList.query.filter_by(user_id=user_id, show_id=show_id, notified=False).first()
    if existing:
        existing.seats_needed = seats_needed
        db.session.commit()
        return existing
    entry = WaitList(user_id=user_id, show_id=show_id, seats_needed=seats_needed)
    db.session.add(entry)
    db.session.commit()
    return entry


def notify_waitlist(show):
    entries = WaitList.query.filter_by(show_id=show.id, notified=False).order_by(WaitList.created_at).all()
    for entry in entries:
        if show.available_seats >= entry.seats_needed:
            try:
                booking_url = f"{current_app.config.get('BASE_URL', 'http://localhost:5000')}/bookings/new/{show.id}"
                msg = Message(
                    subject=f'Seats Available — {show.movie.title}',
                    sender=current_app.config['MAIL_DEFAULT_SENDER'],
                    recipients=[entry.user.email],
                    html=f'''
                        <h3>Good news, {entry.user.name}!</h3>
                        <p>Seats are now available for the show you were waiting for:</p>
                        <ul>
                            <li><strong>Movie:</strong> {show.movie.title}</li>
                            <li><strong>Theatre:</strong> {show.theatre.name}</li>
                            <li><strong>Show Time:</strong> {show.show_time.strftime("%d %b %Y, %I:%M %p")}</li>
                            <li><strong>Available Seats:</strong> {show.available_seats}</li>
                        </ul>
                        <a href="{booking_url}" style="background:#f5c518;color:#000;padding:10px 20px;text-decoration:none;border-radius:5px;font-weight:bold">Book Now</a>
                        <p style="color:grey;font-size:12px;margin-top:20px">Hurry! Seats may fill up quickly.</p>
                    '''
                )
                mail.send(msg)
                entry.notified = True
                db.session.commit()
            except Exception as e:
                current_app.logger.error(f'Failed to send waitlist email to {entry.user.email}: {e}')
