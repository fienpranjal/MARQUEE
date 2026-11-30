from flask import Blueprint, render_template
from app.models.theatre import Theatre
from app.models.show import Show

theatres_bp = Blueprint('theatres', __name__)


@theatres_bp.route('/')
def index():
    theatres = Theatre.query.filter_by(is_active=True).all()
    return render_template('theatres/index.html', theatres=theatres)


@theatres_bp.route('/<int:theatre_id>')
def detail(theatre_id):
    theatre = Theatre.query.get_or_404(theatre_id)
    shows = Show.query.filter_by(theatre_id=theatre_id, is_active=True).all()
    return render_template('theatres/detail.html', theatre=theatre, shows=shows)
