# HarmonyHub

A Flask app that turns one word into a mixtape. Type a word, HarmonyHub searches Last.fm for up to thirty matching songs, you tick the ones you like, and it gives them back as a two-sided cassette tracklist.

Final project for CS110 at the University of San Francisco, by Omyaasree Balaji.

## Pages

- **Home**: the search field, plus a few example words to try.
- **Results**: the matching songs, sorted by how many people listen to them on Last.fm, with a bar comparing each one to the most played match. A tray at the bottom counts what you've picked.
- **Mixtape**: your picks as a cassette, split into side A and side B.

## Run it

```bash
pip install flask requests
export LAST_FM_API_KEY=your_last_fm_api_key
export FLASK_SECRET_KEY=any_long_random_string
python3 HarmonyHub-omyaasree.py
```

Then open http://localhost:5000. Get a Last.fm API key at https://www.last.fm/api/account/create. The keys are read from the environment and are not stored in the code.

## Files

- `HarmonyHub-omyaasree.py`: the Flask routes and the Last.fm search.
- `templates/`: the three pages, plus the cassette drawing they share.
- `static/style.css`: all of the styling.
