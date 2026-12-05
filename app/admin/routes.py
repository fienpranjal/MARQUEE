from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.movie import Movie
from app.models.theatre import Theatre
from app.models.show import Show
from app.models.user import User
from app.models.booking import Booking
from functools import wraps

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.home'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    stats = {
        'movies': Movie.query.count(),
        'theatres': Theatre.query.count(),
        'shows': Show.query.count(),
        'users': User.query.count(),
        'bookings': Booking.query.count(),
    }
    return render_template('admin/dashboard.html', stats=stats)


@admin_bp.route('/movies/add', methods=['GET', 'POST'])
@admin_required
def add_movie():
    if request.method == 'POST':
        mode = request.form.get('mode')
        if mode == 'tmdb':
            from app.services.tmdb_service import get_movie_details
            tmdb_id = int(request.form.get('tmdb_id'))
            if Movie.query.filter_by(tmdb_id=tmdb_id).first():
                flash('Movie already exists.', 'warning')
                return redirect(url_for('admin.add_movie'))
            data = get_movie_details(tmdb_id)
            if not data:
                flash('Could not fetch from TMDB. Check your API key or network, or add manually.', 'danger')
                return redirect(url_for('admin.add_movie'))
            movie = Movie(
                tmdb_id=tmdb_id,
                title=data.get('title'),
                overview=data.get('overview'),
                poster_path=data.get('poster_path'),
                release_date=data.get('release_date'),
                language=data.get('original_language'),
                rating=data.get('vote_average'),
                duration_minutes=data.get('runtime'),
            )
        else:
            import random
            movie = Movie(
                tmdb_id=random.randint(100000, 999999),
                title=request.form.get('title'),
                overview=request.form.get('overview'),
                release_date=request.form.get('release_date'),
                genre=request.form.get('genre'),
                language=request.form.get('language'),
                rating=float(request.form.get('rating') or 0),
                duration_minutes=int(request.form.get('duration_minutes') or 0),
            )
        db.session.add(movie)
        db.session.commit()
        flash('Movie added.', 'success')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/add_movie.html')


@admin_bp.route('/shows/add', methods=['GET', 'POST'])
@admin_required
def add_show():
    if request.method == 'POST':
        from datetime import datetime
        show_time_str = request.form.get('show_time')
        show_time = datetime.strptime(show_time_str, '%Y-%m-%dT%H:%M')
        show = Show(
            movie_id=int(request.form.get('movie_id')),
            theatre_id=int(request.form.get('theatre_id')),
            show_time=show_time,
            price=float(request.form.get('price')),
            available_seats=int(request.form.get('available_seats')),
        )
        db.session.add(show)
        db.session.commit()
        show.generate_seats()
        flash('Show added.', 'success')
        return redirect(url_for('admin.dashboard'))
    movies = Movie.query.filter_by(is_active=True).all()
    theatres = Theatre.query.filter_by(is_active=True).all()
    return render_template('admin/add_show.html', movies=movies, theatres=theatres)


@admin_bp.route('/shows/reschedule/<int:show_id>', methods=['GET', 'POST'])
@admin_required
def reschedule_show(show_id):
    from datetime import datetime
    show = Show.query.get_or_404(show_id)
    theatre = show.theatre
    booked_seats = theatre.total_seats - show.available_seats
    if booked_seats == 0:
        flash('Cannot reschedule — no seats have been booked for this show.', 'warning')
        return redirect(url_for('admin.shows'))
    if request.method == 'POST':
        new_time = datetime.strptime(request.form.get('show_time'), '%Y-%m-%dT%H:%M')
        show.show_time = new_time
        db.session.commit()
        flash(f'Show rescheduled to {new_time.strftime("%d %b %Y, %I:%M %p")}.', 'success')
        return redirect(url_for('admin.shows'))
    return render_template('admin/reschedule_show.html', show=show)


@admin_bp.route('/shows')
@admin_required
def shows():
    all_shows = Show.query.order_by(Show.show_time.desc()).all()
    return render_template('admin/shows.html', shows=all_shows)


@admin_bp.route('/theatres/add', methods=['GET', 'POST'])
@admin_required
def add_theatre():
    if request.method == 'POST':
        theatre = Theatre(
            name=request.form.get('name'),
            location=request.form.get('location'),
            city=request.form.get('city'),
            total_seats=int(request.form.get('total_seats')),
        )
        db.session.add(theatre)
        db.session.commit()
        flash('Theatre added.', 'success')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/add_theatre.html')
