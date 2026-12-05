from flask import Flask
from config import Config
from app.extensions import db, migrate, login_manager, bcrypt, mail


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)

    from app.models import User, Movie, Theatre, Show, Booking, Payment, Cancellation, WaitList, Seat

    from app.auth.routes import auth_bp
    from app.movies.routes import movies_bp
    from app.theatres.routes import theatres_bp
    from app.bookings.routes import bookings_bp
    from app.cancellations.routes import cancellations_bp
    from app.admin.routes import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(movies_bp, url_prefix='/movies')
    app.register_blueprint(theatres_bp, url_prefix='/theatres')
    app.register_blueprint(bookings_bp, url_prefix='/bookings')
    app.register_blueprint(cancellations_bp, url_prefix='/cancellations')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    from app.main import main_bp
    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()
        _safe_add_columns(db)

    return app


def _safe_add_columns(db):
    """Add new columns to existing tables without migrations — safe to run repeatedly."""
    with db.engine.connect() as conn:
        from sqlalchemy import text, inspect
        inspector = inspect(db.engine)
        existing = {c['name'] for c in inspector.get_columns('bookings')}
        if 'booking_ref' not in existing:
            conn.execute(text('ALTER TABLE bookings ADD COLUMN booking_ref VARCHAR(20)'))
            conn.commit()
        if 'qr_code' not in existing:
            conn.execute(text('ALTER TABLE bookings ADD COLUMN qr_code TEXT'))
            conn.commit()
