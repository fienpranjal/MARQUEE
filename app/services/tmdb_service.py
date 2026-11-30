import requests
from flask import current_app


def _get(endpoint, params=None):
    api_key = current_app.config['TMDB_API_KEY']
    base = current_app.config['TMDB_BASE_URL']
    params = params or {}
    params['api_key'] = api_key
    try:
        response = requests.get(f"{base}{endpoint}", params=params, timeout=10)
        if response.ok:
            return response.json()
        current_app.logger.error(f'TMDB error {response.status_code}: {response.text}')
    except requests.exceptions.ConnectTimeout:
        current_app.logger.error('TMDB connection timed out. Check your internet or API key.')
    except requests.exceptions.ConnectionError:
        current_app.logger.error('TMDB connection failed. Check your internet connection.')
    except requests.exceptions.RequestException as e:
        current_app.logger.error(f'TMDB request failed: {e}')
    return None


def search_movies(query):
    data = _get('/search/movie', {'query': query})
    return data.get('results', []) if data else []


def get_movie_details(tmdb_id):
    return _get(f'/movie/{tmdb_id}')


def get_now_playing():
    data = _get('/movie/now_playing')
    return data.get('results', []) if data else []
