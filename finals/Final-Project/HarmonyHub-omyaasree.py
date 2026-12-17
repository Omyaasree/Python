# omyaasree balaji
# CS110
# Final project
# HarmonyHub: search for a word, pick the tracks you like, and get them
# back as a mixtape with its own link you can send to a friend.
#
# Songs come from the iTunes Search API, which needs no key. If a
# Last.fm API key is set, HarmonyHub uses Last.fm instead and falls back
# to iTunes when Last.fm refuses.
#
# Run it with:
#   python3 HarmonyHub-omyaasree.py
# Optional:
#   export LAST_FM_API_KEY=your_key_here


import base64
import json
import os

import requests
from flask import Flask, render_template, request, redirect, url_for


app = Flask(__name__)

# The key comes from the environment so it never lives in the code.
LAST_FM_API_KEY = os.environ.get('LAST_FM_API_KEY', '')

LAST_FM_URL = 'https://ws.audioscrobbler.com/2.0/'
ITUNES_SEARCH_URL = 'https://itunes.apple.com/search'
ITUNES_LOOKUP_URL = 'https://itunes.apple.com/lookup'
LIMIT = 30

# How long the words on a tape's label can be.
MAX_TITLE = 40
MAX_FROM = 30
MAX_NOTE = 140


def to_int(value):
    """APIs send numbers as strings sometimes. Turn them into ints."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def safe_url(value):
    """Only keep https links, so nothing odd ends up in an img, audio or a tag."""
    value = str(value or '')
    return value if value.startswith('https://') else ''


def clip(value, limit):
    return ' '.join(str(value or '').split())[:limit]


def make_track(name, artist, album='', cover='', preview='', listeners=0, track_id=0, url=''):
    return {
        'name': str(name or 'Untitled'),
        'artist': str(artist or 'Unknown artist'),
        'album': str(album or ''),
        'cover': safe_url(cover),
        'preview': safe_url(preview),
        'listeners': to_int(listeners),
        'id': to_int(track_id),
        'url': safe_url(url),
    }


def itunes_track(t):
    """Turn one iTunes result into a HarmonyHub track."""
    cover = str(t.get('artworkUrl100', '')).replace('100x100bb', '200x200bb')
    return make_track(t.get('trackName'), t.get('artistName'), t.get('collectionName'), cover,
                      t.get('previewUrl'), track_id=t.get('trackId'), url=t.get('trackViewUrl'))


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
        data = requests.get(ITUNES_SEARCH_URL, params=params, timeout=10).json()
    except (requests.RequestException, ValueError):
        raise RuntimeError('The music search did not answer. Check your connection and try again.')
    return [itunes_track(t) for t in data.get('results', [])]


def lookup_itunes(ids):
    """Fetch tracks by iTunes ID, in the order given."""
    params = {'id': ','.join(str(i) for i in ids), 'entity': 'song', 'country': 'US'}
    try:
        data = requests.get(ITUNES_LOOKUP_URL, params=params, timeout=10).json()
    except (requests.RequestException, ValueError):
        raise RuntimeError("This tape's songs didn't load. Try again in a moment.")
    found = {t.get('trackId'): itunes_track(t) for t in data.get('results', []) if t.get('wrapperType') == 'track'}
    return [found[i] for i in ids if i in found]


def search_tracks(keyword):
    """Return (tracks, source name). Raises RuntimeError with a message for the page."""
    if LAST_FM_API_KEY:
        try:
            return search_last_fm(keyword), 'Last.fm'
        except RuntimeError:
            pass  # fall through to iTunes
    return search_itunes(keyword), 'iTunes'


# A tape's link holds its songs. iTunes songs are stored by ID, which keeps
# the link short. Songs without an ID (from Last.fm) are packed into the
# link as name and artist.
def pack_songs(tracks):
    if tracks and all(t['id'] for t in tracks):
        return {'ids': '.'.join(str(t['id']) for t in tracks)}
    pairs = [[t['name'], t['artist']] for t in tracks]
    raw = json.dumps(pairs, separators=(',', ':')).encode()
    return {'d': base64.urlsafe_b64encode(raw).decode().rstrip('=')}


def unpack_songs(args):
    # IDs are joined with dots, which forms don't escape. Commas also work.
    ids = [to_int(i) for i in args.get('ids', '').replace(',', '.').split('.')]
    ids = [i for i in ids if i > 0][:LIMIT]
    if ids:
        return lookup_itunes(ids)

    packed = args.get('d', '')
    if not packed:
        return []
    try:
        raw = base64.urlsafe_b64decode(packed + '=' * (-len(packed) % 4))
        pairs = json.loads(raw)
    except (ValueError, TypeError):
        return []
    tracks = []
    for pair in pairs[:LIMIT] if isinstance(pairs, list) else []:
        if isinstance(pair, list) and len(pair) == 2:
            tracks.append(make_track(clip(pair[0], 120), clip(pair[1], 120)))
    return tracks


def label_from(args, keyword):
    """The words written on the tape: title, who it's from, and a note."""
    return {
        'title': clip(args.get('title'), MAX_TITLE) or (f'{keyword} mix' if keyword else 'A mixtape'),
        'sender': clip(args.get('from'), MAX_FROM),
        'note': clip(args.get('note'), MAX_NOTE),
        'custom_title': clip(args.get('title'), MAX_TITLE),
    }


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


# Turn the picked songs into a tape and send the user to its link.
@app.route('/selected_songs', methods=['POST'])
def selected_songs():
    keyword = clip(request.form.get('keyword'), 60)

    # Each checkbox carries its own track as JSON, so no server-side
    # session is needed. That keeps the app working on serverless hosts.
    picked = []
    for value in request.form.getlist('selected_tracks')[:LIMIT]:
        try:
            track = json.loads(value)
        except ValueError:
            continue
        if isinstance(track, dict):
            picked.append(make_track(track.get('name'), track.get('artist'), track_id=track.get('id')))

    if not picked:
        return render_template('selected_songs.html', keyword=keyword, tracks=[], side_a=[], side_b=[],
                               label=label_from({}, keyword), songs={}, error=None)

    return redirect(url_for('tape', k=keyword, **pack_songs(picked)))


# A tape anyone can open from its link.
@app.route('/tape', methods=['GET'])
def tape():
    keyword = clip(request.args.get('k'), 60)
    label = label_from(request.args, keyword)

    try:
        tracks = unpack_songs(request.args)
        error = None
    except RuntimeError as problem:
        tracks, error = [], str(problem)

    # Split the tape into two sides, like a real cassette.
    half = (len(tracks) + 1) // 2

    # The song part of the link, so the label form can keep it.
    songs = {key: request.args[key] for key in ('ids', 'd') if request.args.get(key)}

    return render_template(
        'selected_songs.html',
        keyword=keyword,
        tracks=tracks,
        side_a=tracks[:half],
        side_b=tracks[half:],
        label=label,
        songs=songs,
        error=error,
    )


@app.template_filter('commas')
def commas(number):
    return f'{number:,}'


if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1', port=int(os.environ.get('PORT', 5000)))
