# 🤖 Termux Agents — Pi Coding Agent Toolset for Android

A collection of agent tools that run **100% locally on Termux/Android**, powering the YASHAS TECH automation ecosystem.

---

## 📦 Included Tools

| Tool | Purpose |
|---|---|
| `terminal_recorder.py` | Records terminal sessions into structured JSONL event logs — timestamps, commands, outputs, exit codes. |
| `termux_record.sh` | Shell wrapper for `terminal_recorder.py` — records live sessions with store-and-dump. |
| `demo_recording_generator.py` | Turns recorded session logs into demo videos automatically (FFmpeg + ASS subtitles). |
| `shorts_9router_install.py` | Vertical Shorts video generator demonstrating 9router/omniroute install steps on Termux. |
| `youtube_uploader_google_lib.py` | YouTube uploader using official Google API client (reference implementation). |

---

## 🧬 How This Fits the Automation Chain

```
pi coding agent (orchestrator)
        │  records every action
        ▼
terminal_recorder.py → events.jsonl (structured session log)
        │
        ▼
demo_recording_generator.py → 720x1280 demo MP4
        │
        ▼
shorts engine + thumbnails + SEO metadata
        │
        ▼
YouTube Data API v3 upload (OAuth device flow)
```

Every agent action becomes content. Every session becomes a Short.

---

## ⚙️ Setup

```bash
pkg install python ffmpeg -y

# Record a session
bash termux_record.sh "My mission"

# Generate demo video from the log
python3 demo_recording_generator.py --input sessions/mission.jsonl --output demo.mp4
```

---

## 🛡 Security Notes

- No API keys, tokens, or secrets are stored in this repo.
- Credentials live only in `~/.config/termux-yt/` (gitignored).
- Recorder redacts command output capture of sensitive fields by default.

---

*Part of the YASHAS TECH Termux ecosystem.*