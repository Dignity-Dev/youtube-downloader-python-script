#!/usr/bin/env python3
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

import argparse
import os
import sys

try:
    import yt_dlp
except ImportError:
    print("❌ yt-dlp is not installed. Run: pip install yt-dlp")
    sys.exit(1)


def download_playlist(url: str, output_dir: str, quality: int = 720, audio_only: bool = False):
    """
    Download a YouTube playlist.

    Args:
        url:        Full YouTube playlist URL
        output_dir: Folder to save downloaded files
        quality:    Max video height in pixels (e.g. 720, 1080). Ignored if audio_only=True.
        audio_only: Download audio only as MP3
    """
    os.makedirs(output_dir, exist_ok=True)

    # Output template: PlaylistName/01 - VideoTitle.ext
    output_template = os.path.join(output_dir, "%(playlist)s", "%(playlist_index)s - %(title)s.%(ext)s")

    if audio_only:
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": output_template,
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
            "ignoreerrors": True,          # Skip unavailable videos
            "noplaylist": False,
            "progress_hooks": [progress_hook],
        }
    else:
        ydl_opts = {
            # Best video up to chosen quality + best audio, merged into mp4
            "format": f"bestvideo[height<={quality}]+bestaudio/best[height<={quality}]",
            "merge_output_format": "mp4",
            "outtmpl": output_template,
            "ignoreerrors": True,
            "noplaylist": False,
            "progress_hooks": [progress_hook],
        }

    print(f"\n📥 Starting download...")
    print(f"   Playlist : {url}")
    print(f"   Save to  : {os.path.abspath(output_dir)}")
    print(f"   Mode     : {'Audio only (MP3)' if audio_only else f'Video ({quality}p max)'}\n")

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            ydl.download([url])
        except yt_dlp.utils.DownloadError as e:
            print(f"\n❌ Download error: {e}")
            sys.exit(1)

    print("\n✅ Playlist download complete!")


def progress_hook(d: dict):
    """Print a simple one-line progress indicator."""
    if d["status"] == "downloading":
        filename = os.path.basename(d.get("filename", ""))
        percent  = d.get("_percent_str", "?%").strip()
        speed    = d.get("_speed_str", "?").strip()
        eta      = d.get("_eta_str", "?").strip()
        print(f"\r  ⬇ {filename[:50]:<50} {percent:>6}  {speed:>10}/s  ETA {eta}", end="", flush=True)
    elif d["status"] == "finished":
        print(f"\r  ✔ {os.path.basename(d.get('filename', '')):<60}", flush=True)
    elif d["status"] == "error":
        print(f"\n  ⚠ Error on: {d.get('filename', 'unknown file')}")


def get_playlist_info(url: str):
    """Fetch and display basic playlist metadata without downloading."""
    ydl_opts = {
        "quiet": True,
        "extract_flat": True,   # Don't resolve each video, just list them
        "noplaylist": False,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    if not info:
        print("❌ Could not retrieve playlist info.")
        return

    title   = info.get("title", "Unknown Playlist")
    entries = info.get("entries", [])
    count   = len(entries)

    print(f"\n📋 Playlist  : {title}")
    print(f"   Videos   : {count}")
    print(f"   Uploader : {info.get('uploader', 'Unknown')}\n")

    for i, entry in enumerate(entries, 1):
        print(f"  {i:>3}. {entry.get('title', 'Untitled')}")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Download a YouTube playlist with yt-dlp",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode (prompts for URL)
  python playlist_downloader.py

  # Download at 720p
  python playlist_downloader.py --url "https://youtube.com/playlist?list=PL..." --quality 720

  # Download audio only as MP3
  python playlist_downloader.py --url "https://youtube.com/playlist?list=PL..." --audio-only

  # Preview playlist without downloading
  python playlist_downloader.py --url "https://youtube.com/playlist?list=PL..." --info-only
        """
    )
    parser.add_argument("--url",        type=str, default=None, help="YouTube playlist URL")
    parser.add_argument("--output",     type=str, default="./downloads", help="Output directory (default: ./downloads)")
    parser.add_argument("--quality",    type=int, default=720, choices=[144, 240, 360, 480, 720, 1080, 1440, 2160],
                        help="Max video quality in pixels (default: 720)")
    parser.add_argument("--audio-only", action="store_true", help="Download audio only as MP3")
    parser.add_argument("--info-only",  action="store_true", help="Show playlist info without downloading")
    return parser.parse_args()


def main():
    args = parse_args()

    # Interactive mode if no URL supplied
    url = args.url
    if not url:
        url = input("🔗 Enter YouTube Playlist URL: ").strip()
        if not url:
            print("❌ No URL provided. Exiting.")
            sys.exit(1)

    if args.info_only:
        get_playlist_info(url)
        return

    download_playlist(
        url=url,
        output_dir=args.output,
        quality=args.quality,
        audio_only=args.audio_only,
    )


if __name__ == "__main__":
    main()
