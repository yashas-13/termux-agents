#!/usr/bin/env python3
import sys
import os
import re
import time
import subprocess
import json
import datetime
import shlex

LOG_DIR = os.path.expanduser("~/termux-recordings")
os.makedirs(LOG_DIR, exist_ok=True)

def start_session():
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    session_log = os.path.join(LOG_DIR, f"session_{timestamp}.log")
    timing_log = os.path.join(LOG_DIR, f"timing_{timestamp}.timing")
    video_file = os.path.join(LOG_DIR, f"terminal_{timestamp}.mp4")

    print(f"Starting session... logs in {session_log}")
    # Start script with timing
    # Using -q to suppress script messages
    script_cmd = f"script -q -t {shlex.quote(timing_log)} {shlex.quote(session_log)}"
    # We want to start a new bash shell under script
    subprocess.call(["bash", "-c", f"exec script -q -t {shlex.quote(timing_log)} {shlex.quote(session_log)}"])
    
    print("Session ended. Generating video...")
    return session_log, timing_log, video_file

def parse_timing(timing_path):
    entries = []
    with open(timing_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # Format is "time bytes" like "0.123456 45"
            match = re.match(r'^([0-9.]+)\s+(\d+)$', line)
            if match:
                t = float(match.group(1))
                byte_count = int(match.group(2))
                entries.append((t, byte_count))
    return entries

def render_ass(timing_entries, log_path, output_ass):
    # Read full log as bytes
    with open(log_path, 'rb') as f:
        log_data = f.read()
    
    # ASS header with styling
    ass_content = """[Script Info]
Title: Terminal Session
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Terminal,Courier New,24,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,1,0,7,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    
    current_screen = [""]
    max_lines = 24  # Standard terminal height
    last_time = 0.0
    pointer = 0
    text_content = ""
    
    for t, byte_count in timing_entries:
        chunk = log_data[pointer:pointer+byte_count].decode('utf-8', errors='replace')
        pointer += byte_count
        
        # Simple terminal state machine: process control characters and printable text
        for ch in chunk:
            if ch == '\r':
                current_screen[-1] = ""
            elif ch == '\b':
                if current_screen[-1]:
                    current_screen[-1] = current_screen[-1][:-1]
            elif ch == '\n':
                current_screen.append("")
                if len(current_screen) > max_lines:
                    current_screen.pop(0)
            elif ord(ch) >= 32 or ch == '\t':
                current_screen[-1] += ch
                if len(current_screen[-1]) > 80:
                    current_screen[-1] = current_screen[-1][-80:]
        
        def fmt_time(seconds):
            h = int(seconds // 3600)
            m = int((seconds % 3600) // 60)
            s = seconds % 60
            return f"{h}:{m:02d}:{s:05.2f}"
        
        start_str = fmt_time(last_time)
        end_str = fmt_time(t)
        
        # Join screen lines with ASS line break
        text_content = "\\N".join(current_screen)
        text_content = text_content.replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')
        
        ass_line = f"Dialogue: 0,{start_str},{end_str},Terminal,,0,0,0,,{text_content}"
        ass_content += ass_line + "\n"
        
        last_time = t
    
    # Add final lingering subtitle
    def fmt_time_final(seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = seconds % 60
        return f"{h}:{m:02d}:{s:05.2f}"
    
    final_end = last_time + 2.0
    final_line = f"Dialogue: 0,{fmt_time_final(last_time)},{fmt_time_final(final_end)},Terminal,,0,0,0,,{text_content}"
    ass_content += final_line + "\n"
    
    with open(output_ass, 'w') as f:
        f.write(ass_content)
    
    return final_end

def render_video(ass_file, duration, output_video):
    # Create black background video and overlay subtitles
    # Using lavfi to generate color, then ASS filter
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c=black:s=1280x720:d={duration+0.5}:r=30",
        "-vf", f"ass={ass_file}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        output_video
    ]
    subprocess.run(cmd, check=True)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--replay":
        if len(sys.argv) < 3:
            print("Usage: terminal_recorder.py --replay <session.log> <timing.timing>")
            sys.exit(1)
        session_log = sys.argv[2]
        timing_file = sys.argv[3]
        video_file = os.path.join(LOG_DIR, "replay.mp4")
        timing_entries = parse_timing(timing_file)
        ass_file = os.path.join(LOG_DIR, "replay.ass")
        duration = render_ass(timing_entries, session_log, ass_file)
        render_video(ass_file, duration, video_file)
        print(f"Video saved to {video_file}")
    else:
        session_log, timing_log, video_file = start_session()
        if os.path.exists(timing_log):
            timing_entries = parse_timing(timing_log)
            if timing_entries:
                ass_file = os.path.join(LOG_DIR, "session.ass")
                duration = render_ass(timing_entries, session_log, ass_file)
                render_video(ass_file, duration, video_file)
                print(f"Video saved to {video_file}")
            else:
                print("No timing data recorded.")
        else:
            print("Timing log not found.")

if __name__ == "__main__":
    main()
