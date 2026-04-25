import argparse
import math
import os
import shutil
import struct
import subprocess
from dataclasses import dataclass
from typing import Iterable, List, Sequence, Tuple


@dataclass
class LyricLine:
    text: str
    start: float
    end: float


def _local_exe(name: str) -> str:
    root_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    if os.path.exists(root_path):
        return root_path
    found = shutil.which(name)
    if found:
        return found
    raise RuntimeError(f"{name} not found. Run setup.bat or place {name} in this folder.")


def _run(command: Sequence[str]) -> subprocess.CompletedProcess:
    return subprocess.run(command, check=True, text=True, capture_output=True)


def get_duration(media_path: str) -> float:
    ffprobe = _local_exe("ffprobe.exe")
    result = _run([
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        media_path,
    ])
    return float(result.stdout.strip())


def read_lyrics(lyrics_path: str) -> List[str]:
    with open(lyrics_path, "r", encoding="utf-8-sig") as file:
        lines = [line.strip() for line in file]
    return [line for line in lines if line]


def detect_vocal_segments(vocal_path: str, frame_seconds: float = 0.05) -> List[Tuple[float, float]]:
    ffmpeg = _local_exe("ffmpeg.exe")
    sample_rate = 16000
    frame_samples = max(1, int(sample_rate * frame_seconds))
    command = [
        ffmpeg,
        "-v",
        "error",
        "-i",
        vocal_path,
        "-ac",
        "1",
        "-ar",
        str(sample_rate),
        "-f",
        "s16le",
        "-",
    ]
    raw = subprocess.check_output(command)
    bytes_per_frame = frame_samples * 2
    rms_values: List[float] = []

    for offset in range(0, len(raw), bytes_per_frame):
        chunk = raw[offset:offset + bytes_per_frame]
        if len(chunk) < 2:
            continue
        sample_count = len(chunk) // 2
        samples = struct.unpack("<" + "h" * sample_count, chunk[:sample_count * 2])
        rms = math.sqrt(sum(sample * sample for sample in samples) / sample_count)
        rms_values.append(rms)

    if not rms_values:
        return []

    sorted_rms = sorted(rms_values)
    quiet = sorted_rms[int(len(sorted_rms) * 0.2)]
    loud = sorted_rms[int(len(sorted_rms) * 0.9)]
    threshold = max(quiet * 2.5, loud * 0.12, 150.0)

    segments: List[Tuple[float, float]] = []
    start = None
    last_active = None
    max_gap = 0.45
    min_segment = 0.25

    for index, rms in enumerate(rms_values):
        frame_start = index * frame_seconds
        frame_end = frame_start + frame_seconds
        if rms >= threshold:
            if start is None:
                start = frame_start
            last_active = frame_end
        elif start is not None and last_active is not None and frame_start - last_active > max_gap:
            if last_active - start >= min_segment:
                segments.append((start, last_active))
            start = None
            last_active = None

    if start is not None and last_active is not None and last_active - start >= min_segment:
        segments.append((start, last_active))

    return segments


def _active_position_to_time(segments: Sequence[Tuple[float, float]], position: float) -> float:
    remaining = position
    for start, end in segments:
        segment_duration = end - start
        if remaining <= segment_duration:
            return start + remaining
        remaining -= segment_duration
    return segments[-1][1]


def assign_lyric_times(lines: Sequence[str], vocal_segments: Sequence[Tuple[float, float]], duration: float) -> List[LyricLine]:
    if not lines:
        raise ValueError("Lyrics file does not contain any non-empty lines.")

    if not vocal_segments:
        line_duration = duration / len(lines)
        return [
            LyricLine(text=line, start=index * line_duration, end=(index + 1) * line_duration)
            for index, line in enumerate(lines)
        ]

    total_active = sum(end - start for start, end in vocal_segments)
    if total_active <= 0:
        return assign_lyric_times(lines, [], duration)

    lyric_lines: List[LyricLine] = []
    for index, line in enumerate(lines):
        active_start = total_active * index / len(lines)
        active_end = total_active * (index + 1) / len(lines)
        start = _active_position_to_time(vocal_segments, active_start)
        end = _active_position_to_time(vocal_segments, active_end)
        if end - start < 0.8:
            midpoint = (start + end) / 2
            start = max(0.0, midpoint - 0.4)
            end = min(duration, midpoint + 0.4)
        lyric_lines.append(LyricLine(text=line, start=start, end=end))
    return lyric_lines


def _ass_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    centiseconds = int(round(seconds * 100))
    cs = centiseconds % 100
    total_seconds = centiseconds // 100
    s = total_seconds % 60
    total_minutes = total_seconds // 60
    m = total_minutes % 60
    h = total_minutes // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _ass_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("\n", "\\N")


def write_scrolling_ass(lines: Sequence[LyricLine], ass_path: str, duration: float, width: int, height: int) -> None:
    font_size = 54 if width >= 1280 else 42
    center_x = width // 2
    center_y = height // 2
    line_height = int(font_size * 1.45)
    lead_seconds = 5.0
    trail_seconds = 5.0

    with open(ass_path, "w", encoding="utf-8") as file:
        file.write("[Script Info]\n")
        file.write("ScriptType: v4.00+\n")
        file.write(f"PlayResX: {width}\n")
        file.write(f"PlayResY: {height}\n")
        file.write("WrapStyle: 2\n")
        file.write("ScaledBorderAndShadow: yes\n\n")
        file.write("[V4+ Styles]\n")
        file.write("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n")
        file.write(f"Style: Base,Arial,{font_size},&H00D0D0D0,&H000000FF,&H00141414,&HAA000000,0,0,0,0,100,100,0,0,1,3,1,5,64,64,32,1\n")
        file.write(f"Style: Active,Arial,{font_size},&H0035D9FF,&H000000FF,&H00141414,&HAA000000,1,0,0,0,100,100,0,0,1,4,1,5,64,64,32,1\n\n")
        file.write("[Events]\n")
        file.write("Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")

        for line in lines:
            visible_start = max(0.0, line.start - lead_seconds)
            visible_end = min(duration, line.end + trail_seconds)
            if visible_end <= visible_start:
                visible_end = min(duration, visible_start + 1.0)

            start_y = center_y + int(lead_seconds * line_height / 1.7)
            end_y = center_y - int(trail_seconds * line_height / 1.7)
            move = f"{{\\move({center_x},{start_y},{center_x},{end_y})}}"
            text = _ass_text(line.text)
            file.write(f"Dialogue: 0,{_ass_time(visible_start)},{_ass_time(visible_end)},Base,,0,0,0,,{move}{text}\n")

            active_start = max(visible_start, line.start)
            active_end = min(visible_end, line.end)
            if active_end > active_start:
                active_mid = (active_start + active_end) / 2
                y = center_y + int((line.start - active_mid) * line_height / 1.7)
                file.write(f"Dialogue: 1,{_ass_time(active_start)},{_ass_time(active_end)},Active,,0,0,0,,{{\\pos({center_x},{y})}}{text}\n")


def generate_karaoke_video(
    lyrics_path: str,
    instrumental_path: str,
    vocal_path: str,
    output_path: str,
    width: int = 1280,
    height: int = 720,
) -> str:
    lines = read_lyrics(lyrics_path)
    duration = get_duration(instrumental_path)
    segments = detect_vocal_segments(vocal_path)
    timed_lines = assign_lyric_times(lines, segments, duration)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    ass_path = os.path.splitext(output_path)[0] + ".ass"
    write_scrolling_ass(timed_lines, ass_path, duration, width, height)

    ffmpeg = _local_exe("ffmpeg.exe")
    subtitle_path = ass_path.replace("\\", "/")
    if len(subtitle_path) > 1 and subtitle_path[1] == ":":
        subtitle_path = subtitle_path[0] + "\\:" + subtitle_path[2:]

    command = [
        ffmpeg,
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"color=c=0x101014:s={width}x{height}:r=30:d={duration}",
        "-i",
        instrumental_path,
        "-vf",
        f"subtitles='{subtitle_path}'",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        output_path,
    ]
    subprocess.run(command, check=True)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a scrolling karaoke video from lyric text and separated stems.")
    parser.add_argument("--lyrics", required=True, help="Path to a plain text lyrics file.")
    parser.add_argument("--instrumental", required=True, help="Path to the instrumental/music stem.")
    parser.add_argument("--vocals", required=True, help="Path to the vocal stem used for timing.")
    parser.add_argument("--output", required=True, help="Output video path, usually .mp4.")
    parser.add_argument("--width", type=int, default=1280, help="Video width.")
    parser.add_argument("--height", type=int, default=720, help="Video height.")
    args = parser.parse_args()

    output = generate_karaoke_video(
        lyrics_path=args.lyrics,
        instrumental_path=args.instrumental,
        vocal_path=args.vocals,
        output_path=args.output,
        width=args.width,
        height=args.height,
    )
    print(f"Karaoke video written to: {output}")


if __name__ == "__main__":
    main()
