# Rekordbox Skill for Claude Code

A Claude Code skill for managing and validating Rekordbox DJ libraries using [pyrekordbox](https://github.com/dylanljones/pyrekordbox).

## Features

- **Check USB exports** for tracks missing BPM, key, or analysis
- **Find recently added tracks** in your Rekordbox library
- **List all tracks** on a USB export with metadata
- **Export playlists** to CSV format

## Installation

### 1. Install the skill

```bash
# Clone to your Claude skills directory
git clone https://github.com/adamanz/rekordbox-skill.git ~/.claude/skills/rekordbox
```

### 2. Install pyrekordbox

```bash
# Create a virtual environment
python3 -m venv ~/.venvs/rekordbox
source ~/.venvs/rekordbox/bin/activate
pip install pyrekordbox
```

## Usage

### Check USB for Missing Analysis

Find tracks on your USB that are missing BPM, key, or need re-analysis:

```bash
source ~/.venvs/rekordbox/bin/activate
python ~/.claude/skills/rekordbox/scripts/check_usb_analysis.py /Volumes/YOUR_USB
```

Output:
```
Total tracks on USB: 500
⚠️  Tracks with BPM = 0 (need re-analysis): 12
🔑 Tracks missing Key: 8
```

### List Tracks on USB

```bash
python ~/.claude/skills/rekordbox/scripts/list_usb_tracks.py /Volumes/YOUR_USB
# Or export to CSV
python ~/.claude/skills/rekordbox/scripts/list_usb_tracks.py /Volumes/YOUR_USB --csv tracks.csv
```

### Find Recently Added Tracks

```bash
python ~/.claude/skills/rekordbox/scripts/recent_tracks.py --days 7
```

### Export Playlist to CSV

```bash
# List available playlists
python ~/.claude/skills/rekordbox/scripts/export_playlist.py --xml ~/Documents/rekordbox.xml

# Export specific playlist
python ~/.claude/skills/rekordbox/scripts/export_playlist.py \
  --xml ~/Documents/rekordbox.xml \
  --playlist "My Playlist" \
  --output playlist.csv
```

## Using with Claude Code

Once installed, Claude Code will automatically use this skill when you ask about:
- "Check my rekordbox USB for missing BPM"
- "Find tracks I added this week"
- "List tracks on my USB"
- "Export my playlist to CSV"

## File Structure

```
rekordbox/
├── SKILL.md                    # Skill definition for Claude
├── README.md                   # This file
├── references/
│   └── pyrekordbox-api.md     # API reference documentation
└── scripts/
    ├── check_usb_analysis.py  # Validate USB track analysis
    ├── list_usb_tracks.py     # List/export USB tracks
    ├── recent_tracks.py       # Find recently added tracks
    └── export_playlist.py     # Export playlist to CSV
```

## Requirements

- Python 3.8+
- [pyrekordbox](https://github.com/dylanljones/pyrekordbox)
- Rekordbox 6 or 7

## USB Export Structure

Rekordbox USB exports have this structure:
```
USB_DRIVE/
└── PIONEER/
    ├── rekordbox/
    │   └── export.pdb      # Track database
    └── USBANLZ/            # Analysis files
```

## Troubleshooting

### Database Locked Error
Close Rekordbox before running scripts that access the database.

### Key Extraction Issues (RB 6.6.5+)
See [pyrekordbox documentation](https://github.com/dylanljones/pyrekordbox/discussions/97) for database key extraction.

## License

MIT

## Credits

- [pyrekordbox](https://github.com/dylanljones/pyrekordbox) by Dylan Jones
- Built for use with [Claude Code](https://claude.ai/claude-code)
