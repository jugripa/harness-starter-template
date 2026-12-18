---
name: video-analysis
description: Extract frames and a timestamped transcript from a video file or YouTube URL, then link what was said to what was on screen. Use when analyzing screen recordings, feature walkthroughs, meeting recordings, or demos.
---

# Video Analysis

## Prerequisites
- `ffmpeg` and the `whisper` CLI (`pip install openai-whisper`) installed locally.
- Optional: `yt-dlp` for YouTube URLs.

## 1. Pick the sampling mode
- **Screen recordings / UI walkthroughs / anything with a mouse:** `--mode interval --interval 0.2` (5 frames per second). This is the default for this workspace: it captures every click, hover, and menu so cursor movement can be traced frame by frame.
- **Slide presentations or talking-head video:** `--mode scene --scene-threshold 0.07` (only frames where the picture changes).

## 2. Run the tool
```bash
# Temporary (results in .workspace/tmp/video_analysis/, git-ignored)
./.agents/skills/video-analysis/scripts/analyzer.py --video "path/to/video.mp4" --temp --mode interval --interval 0.2

# Permanent (keep the frames with a guide or project)
./.agents/skills/video-analysis/scripts/analyzer.py --video "path/to/video.mp4" --output-dir "guides/<slug>/source" --mode interval --interval 0.2
```
Useful flags: `--language en|es`, `--start-time 00:01:30 --end-time 00:04:00`, `--whisper-model turbo`.

The tool is non-interactive. If it fails, show the user the error.

## 3. Review the output (two passes)
The output folder contains:
- `frames/` — images named by timestamp, e.g. `frame_00-01-23-400.jpg`.
- `transcript_summary.txt` — transcript lines with `[start -> end]` timestamps.

1. **Speech pass:** read `transcript_summary.txt` end to end. Note every instruction, decision, complaint, or step the speaker describes, with its timestamp.
2. **Visual pass:** for each noted moment, open the frames around that timestamp. Identify where the cursor is, which UI element it targets, and what changed on screen. Skip duplicate frames; there will be many at 0.2 s.
3. **Link them:** pair each spoken statement with the frame that proves it. Flag mismatches (the speaker says "click Save" but the frame shows "Submit").

## 4. Report (adapt to the video)
- **Feature walkthrough:** ordered steps with the frame for each → feeds `video-to-guide`.
- **Feedback session:** list of feedback items, each with timestamp, what was on screen, and the requested change.
- **Bug report:** reproduction steps, expected vs. actual, frame evidence.
- **Meeting:** decisions, action items, open questions.

## 5. Clean up
For `--temp` runs, tell the user where the files are. Delete that run's folder once they no longer need the frames.
