from redis.cluster import NodesManager
from ytmusicapi import YTMusic
import os
import time
from spotipy.oauth2 import SpotifyOAuth
import spotipy
from rapidfuzz import fuzz
from dotenv import load_dotenv

load_dotenv()


# Initializing the Spotify API
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(client_id=os.getenv('SPOTIFY_CLIENT_ID'), client_secret=os.getenv('SPOTIFY_CLIENT_SECRET'), redirect_uri=os.getenv('SPOTIFY_REDIRECT_URI'), scope='user-library-read'))

def normalize(s):
    import re
    s = s.lower()
    s = re.sub(r'\(.*?\)', '', s)
    s = re.sub(r'feat\.?[^-–,]*', '', s)
    s = re.sub(r'[^a-z0-9\s]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def test_oauth():
    """Test if Spotify OAuth is working properly"""
    try:
        print("🔍 Testing Spotify OAuth...")
        
        # Check if environment variables are set
        client_id = os.getenv('SPOTIFY_CLIENT_ID')
        client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        redirect_uri = os.getenv('SPOTIFY_REDIRECT_URI')

        print(client_id, client_secret, redirect_uri)
        
        print(f"✅ Client ID: {'Set' if client_id else '❌ Missing'}")
        print(f"✅ Client Secret: {'Set' if client_secret else '❌ Missing'}")
        print(f"✅ Redirect URI: {'Set' if redirect_uri else '❌ Missing'}")
        
        if not all([client_id, client_secret, redirect_uri]):
            print("❌ OAuth setup incomplete - missing environment variables")
            return False
        
        # Test if we can get current user info (this requires valid auth)
        try:
            current_user = sp.current_user()
            print(f"✅ Authentication successful!")
            print(f"   User: {current_user['display_name']} ({current_user['id']})")
            print(f"   Email: {current_user.get('email', 'Not available')}")
            print(f"   Country: {current_user.get('country', 'Not available')}")
            return True
        except Exception as auth_error:
            print(f"❌ Authentication failed: {str(auth_error)}")
            print("   This usually means you need to complete the OAuth flow first")
            print("   Try running the bot and completing the authorization in your browser")
            return False
            
    except Exception as e:
        print(f"❌ OAuth test failed with error: {str(e)}")
        return False


def search_spotify_tracks(title: str, artists: str):
    query = f"title:{title} artist:{artists[0] if artists else artists}"
    results = sp.search(q=query, type='track', limit=5)
    items = results['tracks']['items']

    if not items:
        return None
    
    best = None
    best_score = -1
    for it in items:
        s_title = normalize(it["name"])
        # ... rest of the function would continue here
        s_artists = normalize(it["artists"]["name"])
        # ... rest of the function woulfuzzd continue here 
        score = (fuzz.token_set_ratio(normalize(title), normalize(s_title)) * 0.7 +
                 fuzz.token_set_ratio(normalize(" ".join(artists)), normalize(s_artists)) * 0.3)
        if score > best_score:
            best_score = score
            best = it
    
    if best and best_score > 75:
        return best["uri"]

    return None
    


if __name__ == "__main__":
    print("🎵 Music Bot OAuth Test")
    print("=" * 40)
    
    # Test OAuth functionality
    oauth_working = test_oauth()
    
    print("\n" + "=" * 40)
    if oauth_working:
        print("🎉 OAuth is working properly!")
        print("You can now use the Spotify API features.")
    else:
        print("⚠️  OAuth needs attention.")
        print("Make sure you have:")
        print("1. Created a .env file with your Spotify credentials")
        print("2. Set up your Spotify app in the Spotify Developer Dashboard")
        print("3. Completed the OAuth authorization flow")

