import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth

env_path = ".env"
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                k, v = line.strip().split("=", 1)
                os.environ[k] = v

client_id = os.environ.get("SPOTIFY_CLIENT_ID")
client_secret = os.environ.get("SPOTIFY_CLIENT_SECRET")

try:
    auth_manager = SpotifyOAuth(
        client_id=client_id, 
        client_secret=client_secret, 
        redirect_uri="http://127.0.0.1:9900/",
        scope="user-library-read,user-follow-read,playlist-read-private"
    )
    sp = spotipy.Spotify(auth_manager=auth_manager)
    playlist_id = '2GwjlHbT1WQdYOYh6px93a'
    
    print("Fetching playlist info...")
    info = sp.playlist(playlist_id)
    print("Success! Playlist name:", info['name'])
    print("Owner:", info['owner']['id'])
    print("Public:", info['public'])
    print("Collaborative:", info['collaborative'])
    
    print("Fetching playlist tracks...")
    tracks = sp.playlist_items(playlist_id)
    print("Success! Total tracks:", tracks['total'])
except Exception as e:
    print(f"Error: {e}")
