from datetime import datetime
from flask import Blueprint, render_template, request
from app.models.movie import Movie
from app.services.tmdb_service import search_movies, get_movie_details

movies_bp = Blueprint('movies', __name__)


@movies_bp.route('/')
def index():
    movies = Movie.query.filter_by(is_active=True).all()
    genres = sorted({
        genre.strip()
        for movie in movies
        for genre in (movie.genre or '').split(',')
        if genre.strip()
    })
    return render_template('movies/index.html', movies=movies, genres=genres)


@movies_bp.route('/<int:movie_id>')
def detail(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    shows = [
        show for show in movie.shows
        if show.is_active and show.show_time >= datetime.utcnow()
    ]
    shows.sort(key=lambda show: show.show_time)
    return render_template('movies/detail.html', movie=movie, shows=shows)


@movies_bp.route('/search')
def search():
    query = request.args.get('q', '')
    results = search_movies(query) if query else []
    return render_template('movies/search.html', results=results, query=query)
