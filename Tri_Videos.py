import subprocess
import cv2
import numpy as np
from pathlib import Path
import yt_dlp

YOUTUBE_URL = "https://www.youtube.com/watch?v=KQGJ7tsII5E"

TEMP_RAW = Path("yt_raw.mp4")
TEMP_30FPS = Path("yt_30fps.mp4")
OUTPUT = Path("yt_sorted_by_volume.mp4")

FPS = 30
DOWNSCALE = 8   # CRUCIAL pour éviter le crash


# -----------------------
# 1. Télécharger depuis YouTube
# -----------------------
def download_youtube(url: str, output: Path):
    print("Téléchargement YouTube...")
    ydl_opts = {
        "format": "bestvideo+bestaudio/best",
        "outtmpl": str(output),
        "merge_output_format": "mp4",
        "quiet": False,
        "noplaylist": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


# -----------------------
# 2. Forcer 30 fps
# -----------------------
def normalize_fps(input_file: Path, output_file: Path):
    print("Normalisation à 30 fps...")
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(input_file),
            "-vf", f"fps={FPS}",
            "-vsync", "cfr",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "18",
            "-an",
            str(output_file)
        ],
        check=True
    )


# -----------------------
# 3. Volume léger d'une frame
# -----------------------
def frame_volume(frame):
    small = cv2.resize(frame, (0, 0), fx=1/DOWNSCALE, fy=1/DOWNSCALE)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    return float(gray.sum())


# -----------------------
# 4. Tri SAFE
# -----------------------
def sort_video_by_volume(input_video: Path, output_video: Path):
    print("Analyse des frames (pass 1)")
    cap = cv2.VideoCapture(str(input_video))
    if not cap.isOpened():
        raise RuntimeError("Impossible d’ouvrir la vidéo")

    frame_info = []
    idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        v = frame_volume(frame)
        frame_info.append((idx, v))
        idx += 1

    cap.release()

    print("Tri...")
    frame_info.sort(key=lambda x: x[1])

    print("Reconstruction vidéo (pass 2)")
    cap = cv2.VideoCapture(str(input_video))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    writer = cv2.VideoWriter(
        str(output_video),
        cv2.VideoWriter_fourcc(*"mp4v"),
        FPS,
        (width, height)
    )

    for idx, _ in frame_info:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if ret:
            writer.write(frame)

    cap.release()
    writer.release()


# -----------------------
# MAIN
# -----------------------
def main():
    download_youtube(YOUTUBE_URL, TEMP_RAW)
    normalize_fps(TEMP_RAW, TEMP_30FPS)
    sort_video_by_volume(TEMP_30FPS, OUTPUT)

    TEMP_RAW.unlink(missing_ok=True)
    TEMP_30FPS.unlink(missing_ok=True)

    print("✅ Terminé :", OUTPUT.resolve())


if __name__ == "__main__":
    main()
