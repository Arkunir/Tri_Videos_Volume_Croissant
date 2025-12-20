import subprocess
import yt_dlp

YOUTUBE_URL = "https://www.youtube.com/watch?v=KQGJ7tsII5E"
OUTPUT = "video_sync_30fps.mp4"

# -----------------------
# 1. Télécharger la vidéo
# -----------------------
ydl_opts = {
    "format": "bestvideo+bestaudio/best",
    "outtmpl": "input.%(ext)s",
    "merge_output_format": "mp4"
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    ydl.download([YOUTUBE_URL])

# -----------------------
# 2. Forcer 30 fps + synchro audio
# -----------------------
ffmpeg_cmd = [
    "ffmpeg",
    "-y",
    "-i", "input.mp4",
    "-vf", "fps=30",
    "-vsync", "cfr",
    "-c:v", "libx264",
    "-preset", "slow",
    "-crf", "18",
    "-c:a", "aac",
    "-movflags", "+faststart",
    OUTPUT
]

subprocess.run(ffmpeg_cmd, check=True)

print("Vidéo générée :", OUTPUT)
