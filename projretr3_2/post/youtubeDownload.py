import yt_dlp
import os

def download_audio(url):
    output_path = os.path.join(os.path.dirname(__file__), '..', 'media', 'audio_files')
    os.makedirs(output_path, exist_ok=True)
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print("Downloaded successfully!")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    download_audio('https://www.youtube.com/watch?v=WNmsURkR2-w')