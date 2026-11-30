from flask import Blueprint, render_template
from app.models.movie import Movie
from app.services.tmdb_service import get_now_playing

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def home():
    movies = Movie.query.filter_by(is_active=True).limit(8).all()
    return render_template('home.html', movies=movies)
