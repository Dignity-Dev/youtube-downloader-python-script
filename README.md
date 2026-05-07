"""
YouTube Playlist Downloader
---------------------------
Downloads all videos in a YouTube playlist using yt-dlp.

Requirements:
    pip install yt-dlp

Usage:
    python playlist_downloader.py
    python playlist_downloader.py --url "https://youtube.com/playlist?list=..." --output "./downloads" --quality 720
"""


Examples:
  # Interactive mode (prompts for URL)
  python playlist_downloader.py

  # Download at 720p
  python playlist_downloader.py --url "https://youtube.com/playlist?list=PL..." --quality 720

  # Download audio only as MP3
  python playlist_downloader.py --url "https://youtube.com/playlist?list=PL..." --audio-only

  # Preview playlist without downloading
  python playlist_downloader.py --url "https://youtube.com/playlist?list=PL..." --info-only
