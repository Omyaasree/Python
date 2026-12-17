# HarmonyHub

A Flask app that turns one word into a mixtape. Type a word, HarmonyHub finds up to thirty matching songs, you play previews and tick the ones you like, and it gives them back as a two-sided cassette tracklist.

Live at https://harmonyhub-eosin.vercel.app

Final project for CS110 at the University of San Francisco, by Omyaasree Balaji.

## Pages

- **Home**: the search field, plus a few example words to try.
- **Results**: the matching songs with album art and a 30-second preview button. A tray at the bottom counts what you've picked.
- **Tape**: your picks as a cassette, split into side A and side B. Every tape has its own link.

## Sharing a tape

- **Write on the label.** Give the tape a name, say who it's from and add a short note. Saving makes a new link with the label on it.
- **Send it to a friend.** The link opens the same tape, with previews and buttons that open each song in Spotify, YouTube Music or Apple Music. Pasted into a chat, it shows a preview card that says who made the tape.
- **Copy the song list.** A numbered list with the link at the end, for chats that don't show previews.
- **Make it a playlist.** Spotify, YouTube Music and Apple Music don't let other sites add playlists to your account, so the tape gives you the list as "Artist - Title" lines or a CSV. Paste or upload it into a transfer tool such as TuneMyMusic or Soundiiz and pick where the playlist should go.

The link holds the tape itself: iTunes song IDs plus the label, so nothing is stored on a server.

## Where the songs come from

By default HarmonyHub uses the iTunes Search API, which needs no key. If you set a Last.fm API key, it searches Last.fm instead and shows each song's listener count as a popularity bar. If Last.fm refuses the request, it falls back to iTunes.

## Run it

```bash
pip install -r requirements.txt
python3 HarmonyHub-omyaasree.py
```

Then open http://localhost:5000. To use Last.fm, set `LAST_FM_API_KEY` before starting the app. The key is read from the environment and is not stored in the code.

## Deploy

The app runs on Vercel as a Python function: `app.py` is the entry point and `vercel.json` sends every request to it. Pushes to `main` that touch this folder deploy automatically.

## Files

- `HarmonyHub-omyaasree.py`: the Flask routes and the song search.
- `app.py`: the entry point for hosting.
- `templates/`: the three pages, plus the cassette drawing they share.
- `static/style.css`: all of the styling.
