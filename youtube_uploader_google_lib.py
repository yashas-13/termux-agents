#!/usr/bin/env python3
"""
Automated YouTube Uploader for Termux.
Handles auto-installation of dependencies, OAuth 2.0 verification, and video upload.
"""
import os
import sys
import json
import subprocess

CONFIG_DIR = os.path.expanduser("~/.config/termux-yt")
os.makedirs(CONFIG_DIR, exist_ok=True)
SECRETS_PATH = os.path.join(CONFIG_DIR, "client_secrets.json")
CREDS_PATH = os.path.join(CONFIG_DIR, "credentials.json")

def install_dependencies():
    try:
        import googleapiclient.discovery
        import google_auth_oauthlib.flow
    except ImportError:
        print("Installing required Google API python packages...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", 
                        "google-api-python-client", "google-auth-oauthlib", "google-auth-httplib2"], check=True)
        print("Dependencies installed successfully.")

# Setup imports after installation
install_dependencies()

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# Scopes required for uploading videos
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def load_credentials():
    creds = None
    if os.path.exists(CREDS_PATH):
        try:
            creds = Credentials.from_authorized_user_file(CREDS_PATH, SCOPES)
        except Exception as e:
            print(f"Error loading credentials: {e}. Re-authenticating...")
    
    # If there are no valid credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing access token...")
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Refresh failed: {e}. Need full login.")
                creds = None
        
        if not creds:
            if not os.path.exists(SECRETS_PATH):
                print(f"\n❌ Error: '{SECRETS_PATH}' not found!")
                print("To upload videos programmatically, you need a Google Cloud Project with the YouTube Data API enabled.")
                print("Follow these steps to generate it:")
                print("1. Go to https://console.cloud.google.com")
                print("2. Create a new project named 'Termux YT Automation'")
                print("3. Search for 'YouTube Data API v3' and enable it.")
                print("4. Go to 'Credentials' -> 'Create Credentials' -> 'OAuth client ID'.")
                print("5. Select Application Type: Desktop App, and name it.")
                print("6. Download the OAuth client JSON file and save it to the VPS at:")
                print(f"   {SECRETS_PATH}")
                print("\nPlease set up client_secrets.json first, then run this script again.\n")
                sys.exit(1)
            
            print("Starting authentication flow...")
            flow = InstalledAppFlow.from_client_secrets_file(SECRETS_PATH, SCOPES)
            # Run local server flow. If headlessly on VPS/SSH, we can forward the port or use console authorization link.
            # Localhost link will be generated.
            creds = flow.run_local_server(port=8080, prompt="consent", open_browser=False)
            
        # Save the credentials for the next run
        with open(CREDS_PATH, "w") as token:
            token.write(creds.to_json())
            print(f"Credentials successfully saved to {CREDS_PATH}")
            
    return creds

def upload_video(video_path, title, description, tags=None, privacy="private"):
    if not os.path.exists(video_path):
        print(f"Error: Video file not found: {video_path}")
        sys.exit(1)
        
    creds = load_credentials()
    youtube = build("youtube", "v3", credentials=creds)
    
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags or [],
            "categoryId": "28"  # Science & Technology
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False
        }
    }
    
    print(f"Uploading '{video_path}' to YouTube...")
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media
    )
    
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Uploaded {int(status.progress() * 100)}%...")
            
    video_id = response.get("id")
    print(f"\n🎉 Success! Video uploaded successfully.")
    print(f"Video ID: {video_id}")
    print(f"URL: https://youtu.be/{video_id}")
    return video_id

def main():
    if len(sys.argv) < 3:
        print("Usage: youtube_uploader.py <video_path> <title> [description] [tags] [privacy]")
        print("Example: youtube_uploader.py video.mp4 'Install 9router' 'Termux install guide' 'termux,9router,ai' private")
        sys.exit(1)
        
    video_path = sys.argv[1]
    title = sys.argv[2]
    description = sys.argv[3] if len(sys.argv) > 3 else "Termux tutorial video by Yashas Tech"
    
    tags_str = sys.argv[4] if len(sys.argv) > 4 else ""
    tags = [t.strip() for t in tags_str.split(",") if t.strip()]
    
    privacy = sys.argv[5] if len(sys.argv) > 5 else "private"
    
    upload_video(video_path, title, description, tags, privacy)

if __name__ == "__main__":
    main()
