import os
from audio_separator.separator import Separator

def separate_audio(file_path: str, output_dir: str = "output", fast_mode: bool = False):
    """
    Separates an audio file into vocals and instrumental tracks.
    If fast_mode is True, uses a faster MDX model instead of BS-Roformer.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Initializing separator for {file_path}...")
    # Initialize the Separator, enable use_autocast for faster inference on supported GPUs
    separator = Separator(output_dir=output_dir, use_autocast=True)
    
    if fast_mode:
        # Use a much faster MDX ONNX model
        model_filename = 'UVR-MDX-NET-Inst_HQ_3.onnx'
        print(f"Fast mode enabled. Loading lighter model: {model_filename}")
    else:
        # Load the highly rated BS-Roformer model (slower but higher quality)
        model_filename = 'model_bs_roformer_ep_317_sdr_12.9755.ckpt'
        print(f"High quality mode. Loading model: {model_filename}")
        
    separator.load_model(model_filename=model_filename)
    
    print("Separation started. This might take a few minutes...")
    # Perform separation
    output_files = separator.separate(file_path)
    
    # The returned paths are relative to the output_dir. Let's make them absolute or easily accessible.
    full_output_paths = [os.path.join(output_dir, f) for f in output_files]
    
    print(f"Separation complete! Files saved to: {full_output_paths}")
    return full_output_paths

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        separate_audio(sys.argv[1])
    else:
        print("Usage: python separator.py <path_to_audio_file>")
