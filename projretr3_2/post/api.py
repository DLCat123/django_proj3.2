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

sp = spotipy.Spotify(
    auth_manager=SpotifyClientCredentials(
        client_id=SPOTIPY_CLIENT_ID,
        client_secret=SPOTIPY_CLIENT_SECRET
    )
)

def search_spotify(query):
    try:
        results = sp.search(q=query, limit=10)
        return results
    except Exception as e:
        print(f"An error occurred: {e}")
        return []

if __name__ == "__main__":
    tracks = search_spotify('Coldplay')
    print(json.dumps(tracks, indent=2))