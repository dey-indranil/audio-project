# High-Fidelity Vocal Remover

This project is an AI-powered audio separation tool designed to extract high-fidelity vocals and instrumental tracks from YouTube links or local audio files. It prioritizes the highest possible quality for the instrumental/music stem by utilizing the state-of-the-art **BS-Roformer** model.

## Features

- **Direct YouTube Ingestion:** Download audio directly from YouTube links using `yt-dlp`.
- **Local File Support:** Process any local `.mp3` or `.wav` file.
- **GPU Accelerated:** Leverages PyTorch with CUDA for fast processing on NVIDIA GPUs.
- **State-of-the-Art Separation:** Uses the `audio-separator` wrapper around BS-Roformer, currently the best model for separating vocals and accompaniment.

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

## Output

After running the command, you will find your files in the `output/` directory:
- `output/downloads/` will contain the raw uncompressed audio downloaded from YouTube.
- `output/stems/` will contain the high-fidelity `Vocals` and `Instrumental` (Music) tracks.

*Note: The first time you run the separator, it will automatically download the necessary model weights (~250MB).*
