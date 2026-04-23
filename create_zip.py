import zipfile
import os

files_to_zip = [
    "main.py",
    "separator.py",
    "downloader.py",
    "run.bat",
    "setup.bat",
    "requirements.txt",
    "README.md",
    "ffmpeg.exe",
    "ffprobe.exe",
    ".gitignore"
]

output_filename = "audio-project-portable.zip"

print(f"Creating {output_filename}...")

with zipfile.ZipFile(output_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
    for f in files_to_zip:
        if os.path.exists(f):
            zipf.write(f)
            print(f"Added {f}")
        else:
            print(f"Warning: {f} not found, skipping.")

print(f"\nDone! You can now share {output_filename}")
