import requests
import os
import json
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from .models import Artist, Album, Song
from django.core.files.base import ContentFile

load_dotenv()

SPOTIPY_CLIENT_ID = os.getenv("API_KEY")
SPOTIPY_CLIENT_SECRET = os.getenv("SECRET_KEY")
SPOTIPY_REDIRECT_URI = os.getenv("REDIRECT_URI")

def get_spotify_client():
    if not SPOTIPY_CLIENT_ID or not SPOTIPY_CLIENT_SECRET:
        print("Warning: Spotify credentials (API_KEY, SECRET_KEY) not found in environment.")
        return None
    try:
        return spotipy.Spotify(
            auth_manager=SpotifyClientCredentials(
                client_id=SPOTIPY_CLIENT_ID,
                client_secret=SPOTIPY_CLIENT_SECRET
            )
        )
    except Exception as e:
        print(f"Error initializing Spotify client: {e}")
        return None

sp = get_spotify_client()

""" searching data """
def search_artist(query):
    try:
        results = sp.search(q=query, type="artist", limit=10)
        return results
    except Exception as e:
        print(f"An error occurred: {e}")
        return []

#SEARCH ALBUM ID
def search_album_id(query):
    try:
        results = sp.search(q=query, type="album", limit=10)
        return results['albums']['items'][0]['id']
    except Exception as e:
        print(f"An error occurred: {e}")
        return []

def search_track(query):
    try:
        results = sp.search(q=query, type="track", limit=10)
        return results
    except Exception as e:
        print(f"An error occurred: {e}")
        return []

""" parsing data """
def parse_album_data(album_id):
    """Return a cleaned, user‑friendly dictionary for a Spotify album.

    The output contains only the most relevant information:
    * ``id`` – Spotify album ID
    * ``name`` – album title
    * ``cover`` – first image URL (or ``None``)
    * ``release_date`` – raw date string
    * ``total_tracks`` – number of tracks reported by Spotify
    * ``artist`` – ``{'id': ..., 'name': ...}``
    * ``tracks`` – list of tracks with a minimal set of fields:
        - ``name``
        - ``duration`` – formatted ``mm:ss`` string
        - ``track_number``
        - ``preview_url`` (may be ``None``)
        - ``spotify_url``
    """
    def _format_ms(ms):
        """Convert milliseconds to ``mm:ss`` string."""
        if not isinstance(ms, (int, float)):
            return None
        minutes = int(ms // 60000)
        seconds = int((ms % 60000) // 1000)
        return f"{minutes}:{seconds:02d}"

    try:
        album = sp.album(album_id)
        # Basic album info
        album_name = album.get('name')
        album_release_date = album.get('release_date')
        album_cover = album.get('images')[0].get('url') if album.get('images') else None
        total_tracks = album.get('total_tracks')
        # Primary artist (first entry)
        artists = album.get('artists', [])
        primary_artist = {
            'id': artists[0].get('id') if artists else None,
            'name': artists[0].get('name') if artists else None,
        }
        # Clean track list
        raw_tracks = album.get('tracks', {}).get('items', [])
        cleaned_tracks = []
        for t in raw_tracks:
            cleaned_tracks.append({
                'name': t.get('name'),
                'duration': _format_ms(t.get('duration_ms')),
                'track_number': t.get('track_number'),
                'preview_url': t.get('preview_url'),
                'spotify_url': t.get('external_urls', {}).get('spotify'),
            })
        return {
            'id': album_id,
            'name': album_name,
            'cover': album_cover,
            'release_date': album_release_date,
            'total_tracks': total_tracks,
            'artist': primary_artist,
            'tracks': cleaned_tracks,
        }
    except Exception as e:
        print(f"An error occurred while parsing album {album_id}: {e}")
        return {}


def search_artist_albums(artist_name):
    try:
        results = sp.search(q=artist_name, type="artist", limit=1)
        items = results.get("artists", {}).get("items", [])
        if not items:
            print(f"No artist found for '{artist_name}'.")
            return []
        artist_id = items[0]["id"]
    except Exception as e:
        print(f"Error searching for artist '{artist_name}': {e}")
        return []

    # 2️⃣ Retrieve all albums for the artist (paginated)
    album_ids = []
    limit = 50  # maximum allowed by Spotify per request
    offset = 0
    while True:
        try:
            albums_response = sp.artist_albums(
                artist_id,
                album_type="album",
                limit=limit,
                offset=offset,
                country="US",  # optional, restrict to a market
            )
        except Exception as e:
            print(f"Error fetching albums for artist '{artist_name}': {e}")
            break

        items = albums_response.get("items", [])
        for album in items:
            album_id = album.get("id")
            if album_id:
                album_ids.append(album_id)

        # Pagination handling
        if albums_response.get("next"):
            offset += limit
        else:
            break

    return album_ids

""" Saving data to database """
def save_artist_album_to_database(artist_name: str):
    """Fetch all albums and tracks for *artist_name* and store them in the DB.

    Steps:
    1️⃣ Resolve the artist via Spotify and create/get the ``Artist`` model.
    2️⃣ Retrieve every album ID for that artist.
    3️⃣ For each album, parse its data, create/get an ``Album`` entry, then create/update ``Song`` entries.
    The function prints a concise summary and returns ``True`` on success.
    """
    # --------------------------------------------------------------
    # 1️⃣ Find the artist on Spotify
    # --------------------------------------------------------------
    results = search_artist(artist_name)
    if not results:
        print(f"[save_artist] No artist found for '{artist_name}'.")
        return False

    artist_info = results["artists"]["items"][0]
    spotify_artist_id = artist_info["id"]
    display_name = artist_info.get("name", artist_name)
    # Safely get the first image URL if available
    images = artist_info.get("images", [])
    image_url = images[0]["url"] if images else ""
    # Genres are a list – store as a comma‑separated string
    genres = ", ".join(artist_info.get("genres", []))

    # --------------------------------------------------------------
    # 2️⃣ Ensure Artist model exists (or create it)
    # --------------------------------------------------------------
    artist_obj, created = Artist.objects.get_or_create(
        spotify_id=spotify_artist_id,
        defaults={
            "name": display_name,
            "image_url": image_url,
            "genres": genres,
        },
    )
    if not created:
        print(f"[save_artist] found existing artist: {artist_obj.name}")

    # --------------------------------------------------------------
    # 3️⃣ Get all album IDs for this artist
    # --------------------------------------------------------------
    album_ids = search_artist_albums(display_name)
    if not album_ids:
        print(f"[save_artist] No albums found for '{display_name}'.")
        return False

    # --------------------------------------------------------------
    # 4️⃣ Iterate over each album and persist Album + Songs
    # --------------------------------------------------------------
    for album_id in album_ids:
        album_data = parse_album_data(album_id)
        if not album_data:
            continue

        # Use get_or_create to avoid duplicates for Albums
        album_obj, created = Album.objects.get_or_create(
            spotify_id=album_id,
            defaults={
                "album_title": album_data.get("name", ""),
                "artist": artist_obj,
                "release_date": album_data.get("release_date"),
            }
        )
        
        # Download cover if it was just created OR if the cover is missing
        if (created or not album_obj.album_cover) and album_data.get("cover"):
            cover_url = album_data["cover"]
            try:
                response = requests.get(cover_url)
                if response.status_code == 200:
                   album_obj.album_cover.save(f"{album_id}.jpg", ContentFile(response.content), save=True)
            except Exception as e:
                print(f"Error downloading cover for {album_obj.album_title}: {e}")

        # ----------------------------------------------------------
        # 5️⃣ Create/Update Song entries for each track
        # ----------------------------------------------------------
        for track in album_data.get("tracks", []):
            spotify_url = track.get("spotify_url", "")
            if not spotify_url:
                continue 

            Song.objects.update_or_create(
                spotify_id=spotify_url,
                defaults={
                    "song_title": track.get("name", ""),
                    "artist": artist_obj,
                    "album": album_obj,
                    "preview_url": track.get("preview_url"),
                    "duration": track.get("duration", ""),
                    "track_number": track.get("track_number", 0),
                }
            )

    print(f"[save_artist] Successfully processed {len(album_ids)} albums for artist '{display_name}'.")
    return True

#does not work
def import_top_50_artists():
    """
    """
    search_query = "Top 50 - Global"
    print(f"Searching for playlist '{search_query}'...")
    
    try:
        # Search for the playlist to get a fresh/valid ID
        search_results = sp.search(q=search_query, type='playlist', limit=1)
        items = search_results.get('playlists', {}).get('items', [])
        
        if not items:
            print("Could not find 'Top 50 - Global' playlist.")
            return

        playlist_id = items[0]['id']
        playlist_name = items[0]['name']
        print(f"Found playlist: '{playlist_name}' (ID: {playlist_id})")

        # Get playlist tracks
        results = sp.playlist_items(playlist_id, additional_types=['track'])

        tracks = results['items']
        
        # Extract unique artist names
        artist_names = set()
        for item in tracks:
            track = item.get('track')
            if track and track.get('artists'):
                # Get the primary artist of each track
                artist_name = track['artists'][0]['name']
                artist_names.add(artist_name)
        
        print(f"Found {len(artist_names)} unique artists. Starting import...")
        
        # Import each artist
        for index, artist in enumerate(artist_names, 1):
            print(f"\n--- Processing {index}/{len(artist_names)}: {artist} ---")
            save_artist_album_to_database(artist)
            
        print("\n[import_top_50] Completed importing top 50 artists!")
        
    except Exception as e:
        print(f"Error importing top 50 artists: {e}")

if __name__ == "__main__":
    import_top_50_artists()