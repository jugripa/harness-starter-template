#!/usr/bin/env python3
import sys
import os
import time
import datetime
import subprocess
import shutil
import signal
from pathlib import Path
import dbus

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib

class FloatingRecorderWindow(Gtk.Window):
    def __init__(self, timestamp):
        super().__init__(title="Screen Recorder")
        
        self.timestamp = timestamp
        self.segments = []
        self.segment_idx = 0
        self.current_video = None
        self.current_audio = None
        self.audio_proc = None
        self.seconds_elapsed = 0
        self.is_paused = False
        self.save_requested = False

        # Floating Borderless Window Properties
        self.set_border_width(4)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_keep_above(True)
        self.set_decorated(False)
        self.set_resizable(False)

        # Allow dragging the window anywhere on screen
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
        self.connect("button-press-event", self.on_button_press)

        # Styling with GTK CSS
        css_provider = Gtk.CssProvider()
        css_content = b"""
        window {
            background-color: #18181b;
            border: 1px solid #3f3f46;
            border-radius: 20px;
        }
        label.timer {
            color: #ef4444;
            font-weight: bold;
            font-size: 13px;
            font-family: monospace;
            margin-left: 8px;
            margin-right: 6px;
        }
        button.action-btn {
            background-color: #27272a;
            color: #f4f4f5;
            font-weight: bold;
            border-radius: 12px;
            padding: 3px 10px;
            border: 1px solid #3f3f46;
            font-size: 12px;
        }
        button.action-btn:hover {
            background-color: #3f3f46;
        }
        button.stop-btn {
            background-color: #dc2626;
            color: #ffffff;
            font-weight: bold;
            border-radius: 12px;
            padding: 3px 10px;
            border: none;
            font-size: 12px;
        }
        button.stop-btn:hover {
            background-color: #b91c1c;
        }
        button.cancel-btn {
            background-color: transparent;
            color: #a1a1aa;
            font-weight: bold;
            border-radius: 12px;
            padding: 3px 6px;
            border: none;
        }
        button.cancel-btn:hover {
            color: #ffffff;
            background-color: #27272a;
        }
        button.restart-btn {
            background-color: transparent;
            color: #fbbf24;
            font-weight: bold;
            border-radius: 12px;
            padding: 2px 4px;
            border: 1px solid transparent;
            font-size: 14px;
        }
        button.restart-btn:hover {
            background-color: rgba(251, 191, 36, 0.15);
            border: 1px solid #fbbf24;
            color: #fcd34d;
        }
        """
        css_provider.load_from_data(css_content)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        # Layout Box
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.add(box)

        # Drag handle hint label
        drag_hint = Gtk.Label(label="⋮⋮")
        drag_hint.set_tooltip_text("Click & drag to move window")
        drag_hint.get_style_context().add_class("cancel-btn")
        box.pack_start(drag_hint, False, False, 0)

        # Live Timer Label
        self.timer_label = Gtk.Label(label="🔴 00:00")
        self.timer_label.get_style_context().add_class("timer")
        box.pack_start(self.timer_label, False, False, 0)

        # Pause / Resume Button
        self.pause_btn = Gtk.Button(label="⏸")
        self.pause_btn.set_tooltip_text("Pause / Resume")
        self.pause_btn.get_style_context().add_class("action-btn")
        self.pause_btn.connect("clicked", self.on_pause_clicked)
        box.pack_start(self.pause_btn, False, False, 0)

        # Restart Button
        restart_btn = Gtk.Button(label="🔄")
        restart_btn.set_tooltip_text("Restart")
        restart_btn.get_style_context().add_class("restart-btn")
        restart_btn.connect("clicked", self.on_restart_clicked)
        box.pack_start(restart_btn, False, False, 0)

        # Stop Button
        stop_btn = Gtk.Button(label="⏹")
        stop_btn.set_tooltip_text("Stop & Save")
        stop_btn.get_style_context().add_class("stop-btn")
        stop_btn.connect("clicked", self.on_stop_clicked)
        box.pack_start(stop_btn, False, False, 0)

        # Cancel Button (X)
        cancel_btn = Gtk.Button(label="✖")
        cancel_btn.set_tooltip_text("Cancel")
        cancel_btn.get_style_context().add_class("cancel-btn")
        cancel_btn.connect("clicked", self.on_cancel_clicked)
        box.pack_start(cancel_btn, False, False, 0)

        # Initialize DBus interface
        self.iface = self.get_iface()

        # Start Video & Audio Streams
        self.setup_recording()

        # Update timer every 1 second
        GLib.timeout_add_seconds(1, self.update_timer)

    def get_iface(self):
        try:
            bus = dbus.SessionBus()
            obj = bus.get_object('org.gnome.Shell.Screencast', '/org/gnome/Shell/Screencast')
            return dbus.Interface(obj, 'org.gnome.Shell.Screencast')
        except Exception:
            return None

    def on_button_press(self, widget, event):
        if event.button == 1:
            self.begin_move_drag(event.button, int(event.x_root), int(event.y_root), event.time)

    def setup_recording(self):
        self.current_video = f"/tmp/raw_screencast_{self.timestamp}_seg{self.segment_idx}.webm"
        self.current_audio = f"/tmp/raw_audio_{self.timestamp}_seg{self.segment_idx}.wav"

        if not self.iface:
            self.iface = self.get_iface()

        try:
            if self.iface:
                success, video_path = self.iface.Screencast(self.current_video, {'draw-cursor': True})
        except Exception:
            self.iface = self.get_iface()
            if self.iface:
                try:
                    success, video_path = self.iface.Screencast(self.current_video, {'draw-cursor': True})
                except Exception as e:
                    print(f"Error starting screencast: {e}", file=sys.stderr)

        self.audio_proc = None
        if shutil.which("pactl"):
            cmd_audio = [
                "ffmpeg", "-y", "-f", "pulse", "-i", "default",
                "-ac", "1", self.current_audio
            ]
            self.audio_proc = subprocess.Popen(cmd_audio, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def stop_current_segment(self):
        try:
            if self.iface:
                self.iface.StopScreencast()
        except Exception:
            try:
                self.iface = self.get_iface()
                if self.iface:
                    self.iface.StopScreencast()
            except Exception:
                pass

        if self.audio_proc and self.audio_proc.poll() is None:
            self.audio_proc.send_signal(signal.SIGINT)
            try:
                self.audio_proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.audio_proc.kill()
        self.audio_proc = None

    def update_timer(self):
        if not self.is_paused:
            self.seconds_elapsed += 1
            mins = self.seconds_elapsed // 60
            secs = self.seconds_elapsed % 60
            self.timer_label.set_text(f"🔴 {mins:02d}:{secs:02d}")
        return True

    def on_pause_clicked(self, widget):
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.stop_current_segment()
            time.sleep(0.3)
            if self.current_video and os.path.exists(self.current_video):
                self.segments.append((self.current_video, self.current_audio))
            self.pause_btn.set_label("▶")
            self.timer_label.set_text(f"⏸ {self.seconds_elapsed//60:02d}:{self.seconds_elapsed%60:02d}")
        else:
            self.segment_idx += 1
            self.pause_btn.set_label("⏸")
            self.timer_label.set_text(f"🔴 {self.seconds_elapsed//60:02d}:{self.seconds_elapsed%60:02d}")
            self.setup_recording()

    def on_restart_clicked(self, widget):
        self.stop_current_segment()
        time.sleep(0.3)
        if self.current_video and os.path.exists(self.current_video):
            self.segments.append((self.current_video, self.current_audio))
        
        # NEVER permanently delete recordings on restart - archive them to backup instead
        backup_dir = Path("/tmp/video_analysis_backups")
        backup_dir.mkdir(parents=True, exist_ok=True)
        for v, a in self.segments:
            if v and os.path.exists(v):
                backup_name = backup_dir / f"discarded_{os.path.basename(v)}"
                shutil.move(v, backup_name)
            if a and os.path.exists(a):
                backup_name = backup_dir / f"discarded_{os.path.basename(a)}"
                shutil.move(a, backup_name)

        self.segments = []
        self.segment_idx = 0
        self.seconds_elapsed = 0
        self.is_paused = False
        self.pause_btn.set_label("⏸")
        self.timer_label.set_text("🔴 00:00")
        self.setup_recording()

    def on_stop_clicked(self, widget):
        self.save_requested = True
        if not self.is_paused:
            self.stop_current_segment()
            time.sleep(0.3)
            if self.current_video and os.path.exists(self.current_video):
                self.segments.append((self.current_video, self.current_audio))
        self.close_ui()

    def on_cancel_clicked(self, widget):
        self.save_requested = False
        if not self.is_paused:
            self.stop_current_segment()
        self.close_ui()

    def close_ui(self):
        self.stop_current_segment()
        self.hide()
        Gtk.main_quit()

def main():
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path("/tmp/video_analysis_recordings")
    output_dir.mkdir(parents=True, exist_ok=True)
    final_file = output_dir / f"rec_{timestamp}.mp4"

    win = FloatingRecorderWindow(timestamp)
    win.show_all()
    Gtk.main()

    # After GTK window closes, perform FFmpeg encoding asynchronously
    if win.save_requested and win.segments:
        time.sleep(0.5)
        # Filter existing segments
        valid_segments = [(v, a) for v, a in win.segments if os.path.exists(v) and os.path.getsize(v) > 0]
        if not valid_segments:
            print("Error: No valid recording segments captured.")
            return

        if len(valid_segments) == 1:
            raw_video, audio_file = valid_segments[0]
            if audio_file and os.path.exists(audio_file) and os.path.getsize(audio_file) > 0:
                merge_cmd = [
                    "ffmpeg", "-y",
                    "-i", raw_video,
                    "-i", audio_file,
                    "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac",
                    str(final_file)
                ]
            else:
                merge_cmd = [
                    "ffmpeg", "-y",
                    "-i", raw_video,
                    "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    str(final_file)
                ]
            subprocess.run(merge_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            # Multi-segment stitching using concat demuxer
            vid_list = Path(f"/tmp/concat_v_{timestamp}.txt")
            aud_list = Path(f"/tmp/concat_a_{timestamp}.txt")
            
            with open(vid_list, "w") as fv:
                for v, _ in valid_segments:
                    fv.write(f"file '{v}'\n")
                    
            has_audio = all(a and os.path.exists(a) and os.path.getsize(a) > 0 for _, a in valid_segments)
            if has_audio:
                with open(aud_list, "w") as fa:
                    for _, a in valid_segments:
                        fa.write(f"file '{a}'\n")
                merge_cmd = [
                    "ffmpeg", "-y",
                    "-f", "concat", "-safe", "0", "-i", str(vid_list),
                    "-f", "concat", "-safe", "0", "-i", str(aud_list),
                    "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac",
                    str(final_file)
                ]
            else:
                merge_cmd = [
                    "ffmpeg", "-y",
                    "-f", "concat", "-safe", "0", "-i", str(vid_list),
                    "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    str(final_file)
                ]
            subprocess.run(merge_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if vid_list.exists():
                vid_list.unlink()
            if aud_list.exists():
                aud_list.unlink()

        print(f"RECORDING_PATH={final_file}", flush=True)

    # Archive temporary segment files rather than hard unlinking
    backup_dir = Path("/tmp/video_analysis_backups")
    backup_dir.mkdir(parents=True, exist_ok=True)
    for v, a in win.segments:
        if v and os.path.exists(v):
            shutil.move(v, backup_dir / os.path.basename(v))
        if a and os.path.exists(a):
            shutil.move(a, backup_dir / os.path.basename(a))

if __name__ == "__main__":
    main()
