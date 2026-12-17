# omyaasree balaji
# CS110
# Final project
# HarmonyHub: search for a word, pick the tracks you like,
# and get them back as a mixtape.
#
# Songs come from the iTunes Search API, which needs no key. If a
# Last.fm API key is set, HarmonyHub uses Last.fm instead and falls back
# to iTunes when Last.fm refuses.
#
# Run it with:
#   python3 HarmonyHub-omyaasree.py
# Optional:
#   export LAST_FM_API_KEY=your_key_here


import json
import os

import requests
from flask import Flask, render_template, request, redirect, url_for


app = Flask(__name__)

# The key comes from the environment so it never lives in the code.
LAST_FM_API_KEY = os.environ.get('LAST_FM_API_KEY', '')

LAST_FM_URL = 'https://ws.audioscrobbler.com/2.0/'
ITUNES_URL = 'https://itunes.apple.com/search'
LIMIT = 30


def to_int(value):
    """APIs send numbers as strings sometimes. Turn them into ints."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def safe_url(value):
    """Only keep https links, so nothing odd ends up in an img or audio tag."""
    value = str(value or '')
    return value if value.startswith('https://') else ''


def make_track(name, artist, album='', cover='', preview='', listeners=0):
    return {
        'name': str(name or 'Untitled'),
        'artist': str(artist or 'Unknown artist'),
        'album': str(album or ''),
        'cover': safe_url(cover),
        'preview': safe_url(preview),
        'listeners': to_int(listeners),
    }


def search_last_fm(keyword):
    """Tracks from Last.fm, most listened first."""
    params = {
        'method': 'track.search',
        'track': keyword,
        'api_key': LAST_FM_API_KEY,
        'format': 'json',
        'limit': LIMIT,
    }
    try:
        data = requests.get(LAST_FM_URL, params=params, timeout=10).json()
    except (requests.RequestException, ValueError):
        raise RuntimeError('Last.fm did not answer.')
    if 'error' in data:
        raise RuntimeError(f'Last.fm said: {data.get("message", "something went wrong")}.')

    tracks = data.get('results', {}).get('trackmatches', {}).get('track', [])
    results = [make_track(t.get('name'), t.get('artist'), listeners=t.get('listeners')) for t in tracks]
    results.sort(key=lambda t: t['listeners'], reverse=True)
    return results


def search_itunes(keyword):
    """Tracks from the iTunes Search API, in Apple's relevance order."""
    params = {'term': keyword, 'media': 'music', 'entity': 'song', 'limit': LIMIT, 'country': 'US'}
    try:
        data = requests.get(ITUNES_URL, params=params, timeout=10).json()
    except (requests.RequestException, ValueError):
        raise RuntimeError('The music search did not answer. Check your connection and try again.')

    results = []
    for t in data.get('results', []):
        cover = str(t.get('artworkUrl100', '')).replace('100x100bb', '200x200bb')
        results.append(make_track(t.get('trackName'), t.get('artistName'), t.get('collectionName'),
                                  cover, t.get('previewUrl')))
    return results


def search_tracks(keyword):
    """Return (tracks, source name). Raises RuntimeError with a message for the page."""
    if LAST_FM_API_KEY:
        try:
            return search_last_fm(keyword), 'Last.fm'
        except RuntimeError:
            pass  # fall through to iTunes
    return search_itunes(keyword), 'iTunes'


# The welcome page is also the search page.
@app.route('/', methods=['GET'])
def welcome():
    return render_template('welcome.html')


# Older links posted to /welcome to reach the search form. Send them home.
@app.route('/welcome', methods=['GET', 'POST'])
def main():
    return redirect(url_for('welcome'))


# Search for songs and show the matches with checkboxes.
@app.route('/form_input', methods=['GET', 'POST'])
def form_input():
    keyword = request.values.get('keyword', '').strip()
    if not keyword:
        return redirect(url_for('welcome'))

    try:
        tracks, source = search_tracks(keyword)
    except RuntimeError as error:
        return render_template('form_input.html', keyword=keyword, tracks=[], top=0, source='', error=str(error))

    # Last.fm gives listener counts for the popularity bars. iTunes doesn't.
    top = max((t['listeners'] for t in tracks), default=0)
    return render_template('form_input.html', keyword=keyword, tracks=tracks, top=top, source=source, error=None)


# Show the tracks the user picked as a mixtape.
@app.route('/selected_songs', methods=['POST'])
def selected_songs():
    keyword = request.form.get('keyword', '').strip()

    # Each checkbox carries its own track as JSON, so no server-side
    # session is needed. That keeps the app working on serverless hosts.
    selected_tracks = []
    for value in request.form.getlist('selected_tracks'):
        try:
            track = json.loads(value)
        except ValueError:
            continue
        if not isinstance(track, dict):
            continue
        selected_tracks.append(make_track(track.get('name'), track.get('artist'), track.get('album'),
                                          track.get('cover'), track.get('preview'), track.get('listeners')))

    # Split the tape into two sides, like a real cassette.
    half = (len(selected_tracks) + 1) // 2
    side_a = selected_tracks[:half]
    side_b = selected_tracks[half:]

    return render_template(
        'selected_songs.html',
        keyword=keyword,
        tracks=selected_tracks,
        side_a=side_a,
        side_b=side_b,
    )


@app.template_filter('commas')
def commas(number):
    return f'{number:,}'


if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1', port=int(os.environ.get('PORT', 5000)))
