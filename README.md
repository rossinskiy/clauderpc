# ClaudeRPC

Discord Rich Presence for Claude Desktop. While `claude.exe` is running it shows a rotating status in your Discord profile, with a system-tray icon to control it.

## Requirements
- Python 3.11+
- Discord desktop running on the same machine

## Setup
```bash
pip install psutil pypresence pystray pillow
python src/main.py
```

Optionally set a custom Discord application id:
```bash
set CLAUDERPC_CLIENT_ID=your_app_id
```

`run_hidden.vbs` launches it without a console window (Windows).

## License
MIT
