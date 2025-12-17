import requests
import os
import json
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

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

def search_spotify(query):
    if not sp:
        print("Spotify client is not available.")
        return []
    try:
        results = sp.search(q=query, limit=10)
        return results
    except Exception as e:
        print(f"An error occurred: {e}")
        return []

if __name__ == "__main__":
    tracks = search_spotify('Coldplay')
    print(json.dumps(tracks, indent=2))