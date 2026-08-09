#!/usr/bin/env python3
import sys
import os
import time
import subprocess
import datetime

def simulate_session(commands):
    timing = []  # List of (relative_time, text_chunk)
    current_time = 0.0
    
    prompt = "~/ $ "
    
    # Init screen
    timing.append((current_time, "Termux Terminal Session Started\n\n"))
    current_time += 1.0
    
    for cmd in commands:
        # Show prompt
        timing.append((current_time, prompt))
        current_time += 0.5
        
        # Type command char by char
        for char in cmd:
            timing.append((current_time, char))
            current_time += 0.1  # 100ms per keystroke
            
        timing.append((current_time, "\n"))
        current_time += 0.2
        
        # Run command and capture output
        try:
            start_run = time.time()
            res = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            elapsed = time.time() - start_run
            output = res.stdout
        except Exception as e:
            output = f"Error running command: {e}\n"
            elapsed = 0.1
            
        # Add output
        timing.append((current_time, output))
        current_time += max(elapsed, 0.5) # Minimum 0.5s pause after output
        timing.append((current_time, "\n"))
        current_time += 0.2
        
    return timing

def render_ass_subtitles(timing_events, output_ass):
    # ASS Header
    ass_content = """[Script Info]
Title: Terminal Session Demo
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Terminal,Courier New,26,&H0000FF00,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,7,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    
    current_screen = [""]
    max_lines = 22
    
    # Process the text stream into events
    for idx, (event_time, chunk) in enumerate(timing_events):
        # Determine duration
        if idx + 1 < len(timing_events):
            next_time = timing_events[idx + 1][0]
        else:
            next_time = event_time + 3.0 # Linger final frame for 3s
            
        # Parse chunk into lines
        for ch in chunk:
            if ch == '\n':
                current_screen.append("")
                if len(current_screen) > max_lines:
                    current_screen.pop(0)
            elif ch == '\r':
                current_screen[-1] = ""
            else:
                current_screen[-1] += ch
                if len(current_screen[-1]) > 80: # wrap
                    current_screen.append("")
                    if len(current_screen) > max_lines:
                        current_screen.pop(0)
                    current_screen[-1] += ch
                    
        # Format time strings
        def fmt_time(seconds):
            h = int(seconds // 3600)
            m = int((seconds % 3600) // 60)
            s = seconds % 60
            return f"{h}:{m:02d}:{s:05.2f}"
            
        start_str = fmt_time(event_time)
        end_str = fmt_time(next_time)
        
        # Prepare text content (escape ASS format characters)
        screen_text = "\\N".join(current_screen)
        screen_text = screen_text.replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')
        
        ass_line = f"Dialogue: 0,{start_str},{end_str},Terminal,,0,0,0,,{screen_text}"
        ass_content += ass_line + "\n"
        
    with open(output_ass, 'w') as f:
        f.write(ass_content)
        
    return next_time

def main():
    commands = [
        "pwd",
        "ls -la --color=never ~/termux-recordings",
        "uname -a",
        "whoami",
        "free -h",
        "uptime"
    ]
    
    print("Simulating command session...")
    events = simulate_session(commands)
    
    output_dir = os.path.expanduser("~/termux-recordings")
    os.makedirs(output_dir, exist_ok=True)
    
    ass_file = os.path.join(output_dir, "demo_session.ass")
    mp4_file = os.path.join(output_dir, "termux_session_record.mp4")
    
    print(f"Generating ASS subtitle file: {ass_file}")
    total_duration = render_ass_subtitles(events, ass_file)
    
    print(f"Rendering MP4 using FFmpeg (duration: {total_duration:.2f}s)...")
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c=black:s=1280x720:d={total_duration}:r=25",
        "-vf", f"ass={ass_file}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        mp4_file
    ]
    
    try:
        subprocess.run(ffmpeg_cmd, check=True)
        print(f"Success! Video recorded at: {mp4_file}")
        print(f"File size: {os.path.getsize(mp4_file) / 1024 / 1024:.2f} MB")
    except subprocess.CalledProcessError as e:
        print(f"FFmpeg error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
