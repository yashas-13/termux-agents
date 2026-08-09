#!/bin/bash
# termux_record.sh - Record terminal session and generate MP4 video
# Usage: termux_record.sh [output_prefix]
# Creates: session_<timestamp>.log, timing_<timestamp>.timing, terminal_<timestamp>.mp4

RECORDER="/data/data/com.termux/files/home/.pi/agent/terminal_recorder.py"
LOG_DIR="$HOME/termux-recordings"

mkdir -p "$LOG_DIR"

echo "========================================"
echo "Termux Terminal Session Recorder"
echo "========================================"
echo "This will start a new bash shell."
echo "Type commands normally. When done, type 'exit'."
echo "The session will be recorded and an MP4 video generated."
echo "========================================"

# Start recording session using script with timing
timestamp=$(date +%Y%m%d_%H%M%S)
session_log="$LOG_DIR/session_${timestamp}.log"
timing_log="$LOG_DIR/timing_${timestamp}.timing"
video_file="$LOG_DIR/terminal_${timestamp}.mp4"

echo "Log files:"
echo "  $session_log"
echo "  $timing_log"
echo ""
echo "Starting session... (type 'exit' to finish)"
echo ""

# Run script command that launches a new bash shell
# -q quiet, -t timing to stderr
script -q -t "$timing_log" "$session_log"

echo ""
echo "Session ended. Generating video..."

# Generate video from logs
python3 "$RECORDER" --replay "$session_log" "$timing_log"

if [ -f "$video_file" ]; then
    echo "Video saved: $video_file"
    ls -la "$video_file"
else
    # Video might have different name
    latest_video=$(ls -t "$LOG_DIR"/terminal_*.mp4 2>/dev/null | head -1)
    if [ -n "$latest_video" ]; then
        echo "Video saved: $latest_video"
    else
        echo "Video generation failed. Check logs in $LOG_DIR"
    fi
fi

echo ""
echo "To play video: mpv $video_file  (or termux-open $video_file)"
