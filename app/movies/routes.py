from flask import Blueprint, render_template, request
from app.models.movie import Movie
from app.services.tmdb_service import search_movies, get_movie_details

movies_bp = Blueprint('movies', __name__)


@movies_bp.route('/')
def index():
    movies = Movie.query.filter_by(is_active=True).all()
    return render_template('movies/index.html', movies=movies)


@movies_bp.route('/<int:movie_id>')
def detail(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    return render_template('movies/detail.html', movie=movie)


@movies_bp.route('/search')
def search():
    query = request.args.get('q', '')
    results = search_movies(query) if query else []
    return render_template('movies/search.html', results=results, query=query)
