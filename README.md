# High-Fidelity Vocal Remover

This project is an AI-powered audio separation tool designed to extract high-fidelity vocals and instrumental tracks from YouTube links or local audio files. It prioritizes the highest possible quality for the instrumental/music stem by utilizing the state-of-the-art **BS-Roformer** model.

## Features

- **Direct YouTube Ingestion:** Download audio directly from YouTube links using `yt-dlp`.
- **Local File Support:** Process any local `.mp3` or `.wav` file.
- **GPU Accelerated:** Leverages PyTorch with CUDA for fast processing on NVIDIA GPUs.
- **State-of-the-Art Separation:** Uses the `audio-separator` wrapper around BS-Roformer, currently the best model for separating vocals and accompaniment.
- **Karaoke Video Output:** Optionally turns a plain text lyrics file into a scrolling lyric video synced from the vocal stem and muxed with the instrumental stem.

## Prerequisites

- Windows OS
- Python 3.10+
- NVIDIA GPU (Recommended for speed)

## Initial Setup

1. **Create and Activate a Virtual Environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install Dependencies:**
   Ensure you have CUDA installed, then install the PyTorch build for CUDA:
   ```powershell
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
   pip install yt-dlp "audio-separator[gpu]"
   ```

3. **FFmpeg Setup:**
   The scripts require `ffmpeg`. You can download the static Windows binaries (`ffmpeg.exe` and `ffprobe.exe`) and place them directly in the root directory of this project.

## Setting Up on a New Machine

To easily move this project to another Windows machine:
1. **Zip the folder**: You can optionally delete the `venv` folder before zipping to save space, but make sure to include all python files, `requirements.txt`, `setup.bat`, `ffmpeg.exe`, and `ffprobe.exe`.
2. **Transfer**: Send the zip file to the new machine and extract it.
3. **Run Setup**: Double-click `setup.bat`. This script will automatically check for Python, create a new virtual environment, and install all required dependencies specific to that machine.

## Usage

A convenient `run.bat` script is provided to automatically use the virtual environment and include the local `ffmpeg` in your PATH.

### Using a YouTube Link
```powershell
.\run.bat "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
```

### Using a Local Audio File
```powershell
.\run.bat "C:\path\to\your\audio_file.mp3"
```

### Fast Mode
Use `--fast` to run the lighter MDX model instead of the high-quality BS-Roformer model:
```powershell
.\run.bat "https://www.youtube.com/watch?v=YOUR_VIDEO_ID" --fast
```

Fast mode is useful for quick previews and works with NVIDIA GPU acceleration when the GPU setup option was selected in `setup.bat`. It is faster, but the separated stems may be slightly lower quality than the default mode.

### Creating a Karaoke Video
Put one lyric line per line in a `.txt` file, then pass it with `--lyrics-file`:
```powershell
.\run.bat "https://www.youtube.com/watch?v=YOUR_VIDEO_ID" --lyrics-file "C:\path\to\lyrics.txt"
```

You can combine karaoke output with fast mode:
```powershell
.\run.bat "https://www.youtube.com/watch?v=YOUR_VIDEO_ID" --fast --lyrics-file "C:\path\to\lyrics.txt"
```

## Output

After running the command, you will find your files in the `output/` directory:
- `output/downloads/` will contain the raw uncompressed audio downloaded from YouTube.
- `output/stems/` will contain the high-fidelity `Vocals` and `Instrumental` (Music) tracks.
- `output/videos/` will contain the generated karaoke video when `--lyrics-file` is provided.

*Note: The first time you run the separator, it will automatically download the necessary model weights (~250MB).*
