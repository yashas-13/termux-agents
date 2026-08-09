#!/usr/bin/env python3
"""
Generate a YouTube Shorts (vertical 9:16) video showing how to install
9router and omniroute on Termux.
"""
import os
import subprocess
import time

def generate_shorts():
    commands = [
        "# 9router + OmniRoute on Termux",
        "",
        "pkg update && pkg upgrade -y",
        "pkg install nodejs git ffmpeg python -y",
        "",
        "# Install 9router globally",
        "npm install -g 9router",
        "",
        "# Verify 9router",
        "9router --version",
        "",
        "# Install OmniRoute (9router CLI wrapper)",
        "npm install -g @9router/omniroute",
        "",
        "# Verify OmniRoute",
        "omniroute --help",
        "",
        "# Initialize 9router config",
        "9router init",
        "",
        "# Start 9router gateway",
        "9router start",
        "",
        "# Test API endpoint",
        "curl http://localhost:20128/v1/models",
        "",
        "Done! 🚀 9router + OmniRoute ready on Termux"
    ]

    timing = []
    current_time = 0.0
    prompt = "~/ $ "

    for i, line in enumerate(commands):
        if line.startswith("#") or line == "":
            # Title/comment line - show briefly
            timing.append((current_time, line + "\n"))
            current_time += 1.2 if line else 0.5
        else:
            # Command - type it out
            timing.append((current_time, prompt))
            current_time += 0.3
            for ch in line:
                timing.append((current_time, ch))
                current_time += 0.05  # Fast typing for shorts
            timing.append((current_time, "\n"))
            current_time += 0.4
            # Simulated output (short)
            if "version" in line or "help" in line:
                out = "v1.2.3\n"
            elif "init" in line:
                out = "Config created at ~/.9router/\n"
            elif "start" in line:
                out = "Gateway running on :20128\n"
            elif "curl" in line:
                out = '{"data":[{"id":"gpt-4o","object":"model"}]}\n'
            else:
                out = "[ok]\n"
            timing.append((current_time, out))
            current_time += 0.8
            timing.append((current_time, "\n"))
            current_time += 0.2

    return timing, current_time

def render_ass_vertical(timing_events, output_ass, total_duration):
    ass_content = f"""[Script Info]
Title: Termux Shorts - 9router Install
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
PlayResX: 720
PlayResY: 1280

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Terminal,JetBrains Mono,36,&H0000FF00,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,7,30,30,50,1
Style: Title,JetBrains Mono,48,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,0,2,30,30,100,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    
    current_screen = [""]
    max_lines = 28  # More lines for vertical
    title_mode = False

    for idx, (event_time, chunk) in enumerate(timing_events):
        if idx + 1 < len(timing_events):
            next_time = timing_events[idx + 1][0]
        else:
            next_time = event_time + 2.0

        for ch in chunk:
            if ch == '\n':
                current_screen.append("")
                if len(current_screen) > max_lines:
                    current_screen.pop(0)
            elif ch == '\r':
                current_screen[-1] = ""
            else:
                current_screen[-1] += ch
                if len(current_screen[-1]) > 35:  # Narrower for vertical
                    overflow = current_screen[-1][35:]
                    current_screen[-1] = current_screen[-1][:35]
                    current_screen.append(overflow)
                    if len(current_screen) > max_lines:
                        current_screen.pop(0)

        def fmt_time(seconds):
            h = int(seconds // 3600)
            m = int((seconds % 3600) // 60)
            s = seconds % 60
            return f"{h}:{m:02d}:{s:05.2f}"

        start_str = fmt_time(event_time)
        end_str = fmt_time(next_time)
        
        style = "Terminal"
        # Detect title lines
        if current_screen and current_screen[0].startswith("#"):
            style = "Title"
        
        screen_text = "\\N".join(current_screen[-max_lines:])
        screen_text = screen_text.replace('\\', '\\\\').replace('{', '\\{').replace('}', '\\}')
        
        ass_line = f"Dialogue: 0,{start_str},{end_str},{style},,0,0,0,,{screen_text}"
        ass_content += ass_line + "\n"

    with open(output_ass, 'w') as f:
        f.write(ass_content)

    return total_duration

def main():
    print("Generating 9router + OmniRoute Termux Shorts...")
    events, duration = generate_shorts()
    print(f"Duration: {duration:.1f}s, Events: {len(events)}")
    
    out_dir = os.path.expanduser("~/termux-recordings")
    os.makedirs(out_dir, exist_ok=True)
    
    ass_file = os.path.join(out_dir, "shorts_9router_install.ass")
    mp4_file = os.path.join(out_dir, "shorts_9router_install.mp4")
    
    print("Rendering ASS...")
    render_ass_vertical(events, ass_file, duration)
    
    print("Rendering MP4 (vertical 720x1280)...")
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c=black:s=720x1280:d={duration}:r=30",
        "-vf", f"ass={ass_file}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "fast", "-crf", "24",
        mp4_file
    ]
    subprocess.run(cmd, check=True)
    
    size = os.path.getsize(mp4_file) / 1024
    print(f"✅ Shorts ready: {mp4_file} ({size:.0f} KB, {duration:.1f}s)")
    
    # Copy to Downloads
    dl = os.path.expanduser("~/storage/downloads/shorts_9router_install.mp4")
    subprocess.run(["cp", mp4_file, dl])
    print(f"📱 Copied to Downloads: {dl}")

if __name__ == "__main__":
    main()