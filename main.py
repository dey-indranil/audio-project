import argparse
import os
import time
from downloader import download_audio
from separator import separate_audio

def process(input_path: str, output_dir: str, fast_mode: bool):
    total_start_time = time.time()
    
    # Determine if input is a URL or a local file
    if input_path.startswith("http://") or input_path.startswith("https://"):
        print("Detected URL. Downloading audio...")
        downloads_dir = os.path.join(output_dir, "downloads")
        audio_file = download_audio(input_path, output_dir=downloads_dir)
    else:
        print("Detected local file.")
        audio_file = input_path
        if not os.path.exists(audio_file):
            print(f"Error: File {audio_file} not found.")
            return

    # Run separation
    print("\n--- Starting Audio Separation ---")
    sep_start_time = time.time()
    
    stems_dir = os.path.join(output_dir, "stems")
    stems = separate_audio(audio_file, output_dir=stems_dir, fast_mode=fast_mode)
    
    sep_end_time = time.time()
    total_end_time = time.time()
    
    print("\n--- Process Complete ---")
    for stem in stems:
        print(f"- {stem}")
        
    print(f"\n--- Timing Report ---")
    print(f"Separation Time: {sep_end_time - sep_start_time:.2f} seconds")
    print(f"Total Processing Time: {total_end_time - total_start_time:.2f} seconds")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Vocal Remover (Phase 1) - Extracts Vocals and Music")
    parser.add_argument("input", help="YouTube URL or path to local audio file")
    parser.add_argument("--output", "-o", default="output", help="Output directory")
    parser.add_argument("--fast", action="store_true", help="Use a faster (but slightly lower quality) model")
    
    args = parser.parse_args()
    process(args.input, args.output, args.fast)
