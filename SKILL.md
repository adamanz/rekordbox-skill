---
name: rekordbox
description: This skill should be used when the user asks to "check rekordbox tracks", "find missing BPM", "validate USB export", "list tracks on USB", "find unanalyzed tracks", "check rekordbox library", "export playlist data", or mentions Rekordbox, pyrekordbox, or DJ library management.
version: 0.1.0
---

# Rekordbox Library Management

Manage and validate Rekordbox DJ libraries using pyrekordbox.

## Setup

Install pyrekordbox if not present:

```bash
pip install pyrekordbox
```

## Core Workflows

### 1. Check USB Export for Missing Analysis

To find tracks on a USB that are missing BPM, key, or other analysis:

```bash
python ~/.claude/skills/rekordbox/scripts/check_usb_analysis.py /Volumes/USB_NAME
```

This script checks the PIONEER folder on the USB and reports:
- Tracks missing BPM
- Tracks missing musical key
- Tracks missing cue points
- Tracks with BPM = 0 (needs re-analysis)

### 2. Find Recently Added Tracks

To find tracks added to the Rekordbox library in the last N days:

```bash
python ~/.claude/skills/rekordbox/scripts/recent_tracks.py --days 7
```

### 3. List All Tracks on USB

To get a full listing of tracks on a USB export:

```bash
python ~/.claude/skills/rekordbox/scripts/list_usb_tracks.py /Volumes/USB_NAME
```

Output includes: Title, Artist, BPM, Key, Rating, Date Added

### 4. Export Playlist to CSV

To export a playlist from Rekordbox XML:

```bash
python ~/.claude/skills/rekordbox/scripts/export_playlist.py --xml ~/Documents/rekordbox.xml --playlist "My Playlist" --output playlist.csv
```

## Common pyrekordbox Patterns

### Reading the Rekordbox Database

```python
from pyrekordbox import Rekordbox6Database

# Open the database (auto-finds location)
db = Rekordbox6Database()

# Get all tracks
for track in db.get_content():
    print(f"{track.Title} - {track.Artist} | BPM: {track.BPM} | Key: {track.Key}")
```

### Reading USB Export (PDB)

```python
from pyrekordbox.pdb import RekordboxPdb

# Read USB export database
pdb = RekordboxPdb("/Volumes/USB_NAME/PIONEER/rekordbox/export.pdb")

# Access tracks
for track in pdb.get_tracks():
    print(f"{track.title} | BPM: {track.tempo/100:.1f}")
```

### Reading XML Export

```python
from pyrekordbox import RekordboxXml

# Read XML
xml = RekordboxXml("rekordbox.xml")

# Get tracks
for track in xml.get_tracks():
    print(f"{track.Name} - {track.Artist}")

# Get playlists
for playlist in xml.get_playlists():
    print(f"Playlist: {playlist.Name}")
```

### Checking Track Analysis Status

```python
def check_analysis(track):
    issues = []
    if not track.BPM or track.BPM == 0:
        issues.append("Missing BPM")
    if not track.Key:
        issues.append("Missing Key")
    # Cue points stored separately in ANLZ files
    return issues
```

## USB Export Structure

Rekordbox USB exports have this structure:

```
USB_DRIVE/
├── PIONEER/
│   ├── rekordbox/
│   │   └── export.pdb          # Track database
│   ├── USBANLZ/
│   │   └── Pxx/                # Analysis files (.DAT, .EXT)
│   └── Contents/
│       └── ...                 # Audio files (if copied)
└── [audio files if at root]
```

## Troubleshooting

### Database Locked Error
Close Rekordbox before running scripts that access the database.

### Key Extraction Issues
For Rekordbox 6.6.5+, pyrekordbox may need additional setup for database key extraction. See: https://github.com/dylanljones/pyrekordbox

### USB Not Detected
Ensure the USB has a valid PIONEER folder with rekordbox subdirectory.

## Additional Resources

### Reference Files
- **`references/pyrekordbox-api.md`** - Full API reference
- **`references/usb-format.md`** - USB export format details

### Scripts
- **`scripts/check_usb_analysis.py`** - Validate USB tracks have analysis
- **`scripts/recent_tracks.py`** - Find recently added tracks
- **`scripts/list_usb_tracks.py`** - List all tracks on USB
- **`scripts/export_playlist.py`** - Export playlist to CSV
