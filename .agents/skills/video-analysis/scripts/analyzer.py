#!/usr/bin/env python3
import argparse
import subprocess
import os
import json
import uuid
import re
import sys
from pathlib import Path
import time

def setup_directories(args):
    if args.temp:
        run_id = f"run_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        base_dir = Path(f".workspace/tmp/video_analysis/{run_id}")
    else:
        if not args.output_dir:
            print("Error: --output-dir is required when --temp is not used.")
            sys.exit(1)
        base_dir = Path(args.output_dir)
        
    frames_dir = base_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    return base_dir, frames_dir

def parse_time_to_seconds(ts_str):
    """Parse time string (HH:MM:SS, MM:SS, or seconds) into float seconds."""
    if not ts_str:
        return 0.0
    parts = str(ts_str).strip().split(':')
    if len(parts) == 3:
        return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
    elif len(parts) == 2:
        return float(parts[0]) * 60 + float(parts[1])
    return float(ts_str)

def format_timestamp(seconds):
    """Format seconds to HH-MM-SS-mmm with millisecond precision."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int(round((seconds - int(seconds)) * 1000))
    return f"{h:02d}-{m:02d}-{s:02d}-{ms:03d}"

def extract_frames(video_path, frames_dir, mode, interval=None, scene_threshold=0.07, start_time=None, end_time=None):
    """Extract frames from video. Returns count of extracted frames."""
    print(f"Extracting frames using mode: {mode} (threshold: {scene_threshold}, start: {start_time}, end: {end_time})...")
    
    start_sec = parse_time_to_seconds(start_time)
    seek_args = []
    if start_time:
        seek_args.extend(["-ss", str(start_time)])
    if end_time:
        seek_args.extend(["-to", str(end_time)])

    if mode == 'interval':
        fps = 1.0 / float(interval)
        cmd = [
            "ffmpeg", "-y"
        ] + seek_args + [
            "-i", str(video_path), 
            "-vf", f"fps={fps},showinfo", 
            "-vsync", "vfr", 
            str(frames_dir / "frame_%04d.jpg")
        ]
    else:
        cmd = [
            "ffmpeg", "-y"
        ] + seek_args + [
            "-i", str(video_path), 
            "-filter:v", f"select='gt(scene,{scene_threshold})',showinfo", 
            "-vsync", "vfr", 
            str(frames_dir / "frame_%04d.jpg")
        ]
        
    result = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    
    if result.returncode != 0 and result.returncode != 1:
        # ffmpeg returns 1 for some non-fatal warnings; only fail on other codes
        print(f"Warning: ffmpeg exited with code {result.returncode}")
    
    # Parse pts_time ONLY from showinfo filter lines (contain 'Parsed_showinfo')
    pts_times = []
    for line in result.stderr.split('\n'):
        if 'Parsed_showinfo' not in line:
            continue
        match = re.search(r'pts_time:([0-9.]+)', line)
        if match:
            pts_times.append(float(match.group(1)))
                
    # Rename sequential frame files to timestamp-based names
    for i, pts_time in enumerate(pts_times):
        old_file = frames_dir / f"frame_{i+1:04d}.jpg"
        if old_file.exists():
            actual_time = start_sec + pts_time
            new_name = f"frame_{format_timestamp(actual_time)}.jpg"
            new_file = frames_dir / new_name
            idx = 1
            while new_file.exists():
                new_name = f"frame_{format_timestamp(actual_time)}_{idx}.jpg"
                new_file = frames_dir / new_name
                idx += 1
            os.rename(old_file, new_file)
    print(f"Extracted and renamed {len(pts_times)} frames.")
    return len(pts_times)

def extract_frames_from_transcript(transcript_path, video_path, frames_dir):
    """Fallback: extract one frame per transcript segment start time."""
    print("Extracting frames based on transcript timestamps...")
    with open(transcript_path, 'r') as f:
        content = f.read()

    pattern = r'\[(\d{2}-\d{2}-\d{2}-\d{3}) -> \d{2}-\d{2}-\d{2}-\d{3}\]'
    matches = re.findall(pattern, content)

    if not matches:
        # Try legacy format without milliseconds
        pattern = r'\[(\d{2}-\d{2}-\d{2}) -> \d{2}-\d{2}-\d{2}\]'
        matches = re.findall(pattern, content)

    for ts in matches:
        # Convert HH-MM-SS-mmm or HH-MM-SS to ffmpeg timestamp HH:MM:SS.mmm
        parts = ts.split('-')
        if len(parts) == 4:
            ffmpeg_ts = f"{parts[0]}:{parts[1]}:{parts[2]}.{parts[3]}"
        else:
            ffmpeg_ts = ts.replace('-', ':')
        output_file = frames_dir / f"frame_{ts}.jpg"
        
        cmd = [
            "ffmpeg", "-y", "-ss", ffmpeg_ts, "-i", str(video_path),
            "-frames:v", "1", "-q:v", "2", str(output_file)
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Extracted {len(matches)} frames from transcript timestamps.")


def extract_audio(video_path, base_dir):
    """Extract audio track from video to WAV."""
    print("Extracting audio...")
    audio_path = base_dir / "audio.wav"
    cmd = [
        "ffmpeg", "-y", "-i", str(video_path), 
        "-q:a", "0", "-map", "a", 
        str(audio_path)
    ]
    result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if result.returncode != 0:
        print(f"Error: Audio extraction failed (ffmpeg exit code {result.returncode}).")
        print("The video may not contain an audio track.")
        sys.exit(1)
    return audio_path

def run_whisper(audio_path, base_dir, model="turbo", language=None, threads=None):
    """Transcribe audio with Whisper and produce transcript_summary.txt."""
    print(f"Running Whisper (model: {model}, language: {language}, threads: {threads})...")
    cmd = [
        "whisper", str(audio_path), 
        "--model", model, 
        "--output_dir", str(base_dir), 
        "--output_format", "json"
    ]
    if language:
        cmd.extend(["--language", language])
    if threads:
        cmd.extend(["--threads", str(threads)])
        
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"Error: Whisper transcription failed (exit code {result.returncode}).")
        sys.exit(1)
    
    json_path = base_dir / f"{audio_path.stem}.json"
    if json_path.exists():
        with open(json_path, 'r') as f:
            data = json.load(f)
        
        summary_path = base_dir / "transcript_summary.txt"
        with open(summary_path, 'w') as f:
            for segment in data.get('segments', []):
                start_str = format_timestamp(segment['start'])
                end_str = format_timestamp(segment['end'])
                f.write(f"[{start_str} -> {end_str}] {segment['text'].strip()}\n")
        print(f"Transcript summary written to {summary_path}")
        return summary_path
    
    print("Error: Whisper did not produce a JSON output file.")
    sys.exit(1)

def extract_youtube_via_ytdlp(video_url, base_dir, frames_dir):
    """Extract original captions and storyboard frames directly from YouTube via yt-dlp."""
    import urllib.request
    import shutil

    ytdlp_bin = shutil.which("yt-dlp") or os.path.expanduser("~/.local/bin/yt-dlp")
    if not os.path.exists(ytdlp_bin):
        return None, 0

    print(f"Fetching YouTube metadata and captions via yt-dlp for: {video_url}")
    cmd = [ytdlp_bin, "--js-runtimes", "node", "--dump-single-json", str(video_url)]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"Warning: yt-dlp metadata fetch failed: {res.stderr[-300:]}")
        return None, 0

    info = json.loads(res.stdout)
    summary_path = None

    # 1. Extract original non-translated captions (json3)
    auto_caps = info.get("automatic_captions", {})
    subs = info.get("subtitles", {})
    tracks = auto_caps.get("en-orig") or subs.get("en") or auto_caps.get("en") or []
    orig_json3 = [t for t in tracks if "tlang=" not in t.get("url", "") and t.get("ext") == "json3"]
    if orig_json3:
        try:
            req = urllib.request.Request(orig_json3[0]["url"], headers={"User-Agent": "Mozilla/5.0"})
            raw = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8"))
            lines = []
            for ev in raw.get("events", []):
                segs = ev.get("segs", [])
                txt = "".join(seg.get("utf8", "") for seg in segs).replace("\n", " ").strip()
                if not txt:
                    continue
                start_s = ev.get("tStartMs", 0) / 1000.0
                dur_s = ev.get("dDurationMs", 2000) / 1000.0
                end_s = start_s + dur_s
                lines.append(f"[{format_timestamp(start_s)} -> {format_timestamp(end_s)}] {txt}")
            summary_path = base_dir / "transcript_summary.txt"
            summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print(f"Extracted {len(lines)} original YouTube caption segments to {summary_path}")
        except Exception as e:
            print(f"Warning: Failed to download YouTube caption track: {e}")

    # 2. Extract high-resolution storyboard sheets if direct video stream is SABR-restricted
    sb_formats = [f for f in info.get("formats", []) if f.get("format_id", "").startswith("sb")]
    saved_frames = 0
    if sb_formats:
        sb = sb_formats[-1]
        for idx, frag in enumerate(sb.get("fragments", [])):
            url = frag.get("url")
            if url:
                try:
                    data = urllib.request.urlopen(url, timeout=15).read()
                    (frames_dir / f"storyboard_{idx:02d}.jpg").write_bytes(data)
                    saved_frames += 1
                except Exception:
                    pass
        if saved_frames:
            print(f"Extracted {saved_frames} high-resolution storyboard sheets to {frames_dir}")

    return summary_path, saved_frames


def main():
    parser = argparse.ArgumentParser(description="Deterministic Video Analysis Tool")
    parser.add_argument("--video", required=True, help="Path to the video file or YouTube URL")
    parser.add_argument("--temp", action="store_true", help="Store output in a temporary workspace directory")
    parser.add_argument("--output-dir", help="Directory to save output (required if not --temp)")
    parser.add_argument("--mode", choices=["scene", "interval"], default="scene", help="Frame extraction mode")
    parser.add_argument("--interval", type=float, default=5.0, help="Interval in seconds for 'interval' mode")
    parser.add_argument("--scene-threshold", type=float, default=0.07, help="Threshold for scene detection (lower = more sensitive, default 0.07)")
    parser.add_argument("--start-time", default=None, help="Start time for extraction (e.g. 00:04:45 or seconds)")
    parser.add_argument("--end-time", default=None, help="End time for extraction (e.g. 01:06:18 or seconds)")
    parser.add_argument("--transcript", default=None, help="Path to pre-existing transcript file to copy instead of running Whisper")
    parser.add_argument("--skip-whisper", action="store_true", help="Skip whisper transcription if transcript already exists")
    parser.add_argument("--whisper-model", default="turbo", help="Whisper model to use")
    parser.add_argument("--language", default=None, help="Spoken language in the audio (e.g., en)")
    parser.add_argument("--threads", type=int, default=None, help="Number of CPU threads for Whisper")
    
    args = parser.parse_args()
    
    is_url = str(args.video).startswith("http://") or str(args.video).startswith("https://")
    is_youtube = is_url and ("youtube.com" in str(args.video) or "youtu.be" in str(args.video))
    video_path = args.video if is_url else Path(args.video)
    if not is_url and not video_path.exists():
        print(f"Error: Video file not found: {video_path}")
        sys.exit(1)
        
    base_dir, frames_dir = setup_directories(args)
    print(f"Processing in: {base_dir}")

    if is_youtube:
        yt_summary, yt_frames = extract_youtube_via_ytdlp(video_path, base_dir, frames_dir)
        if yt_summary:
            print("\nProcessing complete (YouTube native extraction)!")
            print(f"Data is available at: {base_dir}")
            if args.temp:
                print("Note: This is a temporary directory. The agent should handle cleanup or advise the user.")
            return
    
    # --- Frame Extraction with automatic fallback ---
    num_frames = 0
    if args.mode == 'scene':
        # Try scene detection with progressively lower thresholds
        thresholds = [args.scene_threshold]
        # Add retry thresholds below the initial one
        for candidate in [0.2, 0.15, 0.1, 0.05, 0.03]:
            if candidate < args.scene_threshold:
                thresholds.append(candidate)
        
        for threshold in thresholds:
            num_frames = extract_frames(video_path, frames_dir, 'scene', scene_threshold=threshold, start_time=args.start_time, end_time=args.end_time)
            if num_frames > 0:
                break
            print(f"  No frames at threshold {threshold}, trying lower...")
        
        if num_frames == 0:
            print("\n[!] Scene detection found no frames at any threshold.")
            print("    Will fall back to transcript-based frame extraction after transcription.")
    else:
        num_frames = extract_frames(video_path, frames_dir, args.mode, args.interval, args.scene_threshold, start_time=args.start_time, end_time=args.end_time)
    
    summary_path = None
    if args.transcript:
        import shutil
        dest = base_dir / "transcript_summary.txt"
        shutil.copyfile(args.transcript, dest)
        summary_path = dest
        print(f"Used pre-existing transcript: {summary_path}")
        args.skip_whisper = True

    if not args.skip_whisper:
        # --- Audio + Transcription ---
        audio_path = extract_audio(video_path, base_dir)
        summary_path = run_whisper(audio_path, base_dir, args.whisper_model, args.language, args.threads)
    else:
        print("Skipping Whisper transcription as requested.")
        existing_summary = base_dir / "transcript_summary.txt"
        if existing_summary.exists():
            summary_path = existing_summary
    
    # --- Transcript-based fallback if scene detection yielded nothing ---
    if num_frames == 0 and summary_path:
        print("\nFalling back to transcript-based frame extraction...")
        extract_frames_from_transcript(summary_path, video_path, frames_dir)
    
    print("\nProcessing complete!")
    print(f"Data is available at: {base_dir}")
    if args.temp:
        print("Note: This is a temporary directory. The agent should handle cleanup or advise the user.")

if __name__ == "__main__":
    main()
