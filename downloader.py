import yt_dlp
import os

def download_audio(url: str, output_dir: str = "downloads") -> str:
    """
    Downloads audio from a YouTube URL and converts it to WAV.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
        }],
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'quiet': False
    }
    
    print(f"Downloading from {url}...")
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        
        try:
            # yt-dlp 2023+ stores the final processed file in requested_downloads
            downloaded_file = info['requested_downloads'][0]['filepath']
        except (KeyError, IndexError):
            # Fallback if requested_downloads is not available
            downloaded_file = ydl.prepare_filename(info)
            base, _ = os.path.splitext(downloaded_file)
            downloaded_file = base + '.wav'
            
    print(f"Downloaded to {downloaded_file}")
    return downloaded_file

if __name__ == "__main__":
    # Test block
    import sys
    if len(sys.argv) > 1:
        download_audio(sys.argv[1])
    else:
        print("Usage: python downloader.py <youtube_url>")
