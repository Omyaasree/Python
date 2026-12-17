# omyaasree balaji
# CS110
# Final project
# HarmonyHub: search Last.fm for a word, pick the tracks you like,
# and get them back as a mixtape.
#
# Run it with:
#   export LAST_FM_API_KEY=your_key_here
#   python3 HarmonyHub-omyaasree.py


import json
import os

import requests
from flask import Flask, render_template, request, redirect, url_for


app = Flask(__name__)

# The key comes from the environment so it never lives in the code.
LAST_FM_API_KEY = os.environ.get('LAST_FM_API_KEY', '')

LAST_FM_URL = 'https://ws.audioscrobbler.com/2.0/'


def to_int(value):
    """Last.fm sends listener counts as strings. Turn them into numbers."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def search_tracks(keyword):
    """Ask Last.fm for tracks that match the keyword.

    Returns a list of dicts with name, artist and listeners, sorted by
    listeners, or raises RuntimeError with a message for the page.
    """
    if not LAST_FM_API_KEY:
        raise RuntimeError('HarmonyHub needs a Last.fm API key. Set LAST_FM_API_KEY and restart the app.')

    params = {
        'method': 'track.search',
        'track': keyword,
        'api_key': LAST_FM_API_KEY,
        'format': 'json',
        'limit': 30,
    }
    try:
        response = requests.get(LAST_FM_URL, params=params, timeout=10)
        data = response.json()
    except (requests.RequestException, ValueError):
        raise RuntimeError('Last.fm did not answer. Check your connection and try again.')

    if 'error' in data:
        raise RuntimeError(f'Last.fm said: {data.get("message", "something went wrong")}.')

    tracks = data.get('results', {}).get('trackmatches', {}).get('track', [])

    results = []
    for track in tracks:
        results.append({
            'name': track.get('name', 'Untitled'),
            'artist': track.get('artist', 'Unknown artist'),
            'listeners': to_int(track.get('listeners')),
        })

    results.sort(key=lambda t: t['listeners'], reverse=True)
    return results


# The welcome page is also the search page.
@app.route('/', methods=['GET'])
def welcome():
    return render_template('welcome.html')


# Older links posted to /welcome to reach the search form. Send them home.
@app.route('/welcome', methods=['GET', 'POST'])
def main():
    return redirect(url_for('welcome'))


# Search Last.fm and show the matching tracks with checkboxes.
@app.route('/form_input', methods=['GET', 'POST'])
def form_input():
    keyword = request.values.get('keyword', '').strip()
    if not keyword:
        return redirect(url_for('welcome'))

    try:
        tracks = search_tracks(keyword)
    except RuntimeError as error:
        return render_template('form_input.html', keyword=keyword, tracks=[], top=0, error=str(error))

    top = tracks[0]['listeners'] if tracks else 0
    return render_template('form_input.html', keyword=keyword, tracks=tracks, top=top, error=None)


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
        selected_tracks.append({
            'name': str(track.get('name', 'Untitled')),
            'artist': str(track.get('artist', 'Unknown artist')),
            'listeners': to_int(track.get('listeners')),
        })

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
