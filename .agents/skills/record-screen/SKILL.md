---
name: record-screen
description: Record the user's screen and microphone with a floating stop button, then hand the video to video-analysis. Use when the user says "record my screen", "start recording", or wants to capture a walkthrough or feedback session.
---

# Record Screen

## Platform
- **Linux (GNOME / X11 or Wayland):** use the floating recorder below. Needs `ffmpeg`, `pactl` (PulseAudio/PipeWire), `python3-gi` (GTK 3), and `python3-dbus`.
- **macOS:** ask the user to record with **Cmd + Shift + 5** (enable microphone in *Options*), then give you the file path.
- **Windows:** ask the user to record with **Win + Alt + R** (Xbox Game Bar) or the Snipping Tool's video mode, then give you the file path.

## Steps (Linux)
1. Start the recorder **in the background** (it blocks until the user clicks stop):
   ```bash
   ./.agents/skills/record-screen/scripts/floating_recorder.py
   ```
2. Tell the user a floating window with a **Stop Recording** button is on their screen.
3. When the command finishes it prints `RECORDING_PATH=/tmp/video_analysis_recordings/rec_<timestamp>.mp4`.
4. Immediately run the `video-analysis` skill on that file with 0.2 s sampling (screen recordings always need it to follow the cursor):
   ```bash
   ./.agents/skills/video-analysis/scripts/analyzer.py --video "<RECORDING_PATH>" --temp --mode interval --interval 0.2
   ```
5. Continue with whatever the user recorded it for (e.g. `video-to-guide`, or a feedback report).
