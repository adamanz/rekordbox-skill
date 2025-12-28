# pyrekordbox API Reference

## Installation

```bash
pip install pyrekordbox
```

## Core Modules

### 1. Rekordbox6Database - Main Library Database

Access the Rekordbox 6/7 SQLite database directly.

```python
from pyrekordbox import Rekordbox6Database

# Auto-find database location
db = Rekordbox6Database()

# Or specify path
db = Rekordbox6Database(path="/path/to/master.db")
```

#### Get All Tracks
```python
for track in db.get_content():
    print(track.Title)
    print(track.Artist)
    print(track.Album)
    print(track.BPM)
    print(track.Key)
    print(track.Rating)       # 0-5
    print(track.DateAdded)
    print(track.FilePath)
    print(track.Genre)
    print(track.Comment)
    print(track.Duration)     # seconds
    print(track.Bitrate)
    print(track.Label)
```

#### Get Playlists
```python
for playlist in db.get_playlists():
    print(playlist.Name)
    print(playlist.ParentId)  # For folder hierarchy
```

### 2. RekordboxXml - XML Export Files

Read/write Rekordbox XML exports (most compatible format).

```python
from pyrekordbox import RekordboxXml

xml = RekordboxXml("rekordbox.xml")
```

#### Track Attributes in XML
```python
for track in xml.get_tracks():
    track.TrackID          # Internal ID
    track.Name             # Title
    track.Artist
    track.Album
    track.AverageBpm       # BPM as float
    track.Tonality         # Musical key (e.g., "5A")
    track.Genre
    track.Rating           # 0-255 (divide by 51 for 0-5 stars)
    track.Location         # File path (URL encoded)
    track.TotalTime        # Duration in seconds
    track.DateAdded
    track.Comments
    track.Label
```

#### Playlist Access
```python
for playlist in xml.get_playlists():
    playlist.Name
    playlist.Type          # 0=folder, 1=playlist
    playlist.Entries       # Number of tracks
    playlist.PlaylistEntries  # List of entries
```

### 3. RekordboxPdb - USB Export Database

Read USB/SD export databases (export.pdb).

```python
from pyrekordbox.pdb import RekordboxPdb

pdb = RekordboxPdb("/Volumes/USB/PIONEER/rekordbox/export.pdb")
```

#### PDB Track Fields
```python
for track in pdb.get_tracks():
    track.id
    track.title
    track.artist
    track.album
    track.genre
    track.tempo          # BPM * 100 (divide by 100 for actual BPM)
    track.key            # Key ID (need to map to key name)
    track.rating         # 0-5
    track.comment
    track.duration       # seconds
    track.bitrate
    track.path           # File path on USB
```

### 4. ANLZ Files - Analysis Data

Read waveform and cue point data.

```python
from pyrekordbox.anlz import AnlzFile

anlz = AnlzFile("/path/to/ANLZ0000.DAT")

# Get cue points
for cue in anlz.cue_list:
    print(cue.type)      # 0=cue, 1=loop
    print(cue.time)      # Position in ms
    print(cue.name)

# Get beat grid
for beat in anlz.beat_grid:
    print(beat.beat_number)
    print(beat.tempo)
    print(beat.time)
```

## Common Patterns

### Find Tracks Missing Analysis
```python
def get_unanalyzed_tracks(db):
    unanalyzed = []
    for track in db.get_content():
        issues = []
        if not track.BPM or track.BPM == 0:
            issues.append("BPM")
        if not track.Key:
            issues.append("Key")
        if issues:
            unanalyzed.append((track, issues))
    return unanalyzed
```

### Export Tracks to CSV
```python
import csv

def export_to_csv(db, output_path):
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Title', 'Artist', 'BPM', 'Key', 'Genre'])
        for track in db.get_content():
            writer.writerow([
                track.Title,
                track.Artist,
                track.BPM,
                track.Key,
                track.Genre
            ])
```

### Find Duplicates
```python
from collections import defaultdict

def find_duplicates(db):
    by_name = defaultdict(list)
    for track in db.get_content():
        key = (track.Title.lower(), track.Artist.lower())
        by_name[key].append(track)

    duplicates = {k: v for k, v in by_name.items() if len(v) > 1}
    return duplicates
```

### Filter by BPM Range
```python
def tracks_in_bpm_range(db, min_bpm, max_bpm):
    return [
        track for track in db.get_content()
        if track.BPM and min_bpm <= track.BPM <= max_bpm
    ]
```

### Filter by Key
```python
def tracks_in_key(db, key):
    return [
        track for track in db.get_content()
        if track.Key and track.Key.upper() == key.upper()
    ]
```

## Key Mapping

Rekordbox uses both Camelot and Open Key notation:

| Camelot | Open Key | Major | Minor |
|---------|----------|-------|-------|
| 1A      | 6m       | -     | Ab m  |
| 1B      | 6d       | B     | -     |
| 2A      | 7m       | -     | Eb m  |
| 2B      | 7d       | F#    | -     |
| 3A      | 8m       | -     | Bb m  |
| 3B      | 8d       | Db    | -     |
| 4A      | 9m       | -     | F m   |
| 4B      | 9d       | Ab    | -     |
| 5A      | 10m      | -     | C m   |
| 5B      | 10d      | Eb    | -     |
| 6A      | 11m      | -     | G m   |
| 6B      | 11d      | Bb    | -     |
| 7A      | 12m      | -     | D m   |
| 7B      | 12d      | F     | -     |
| 8A      | 1m       | -     | A m   |
| 8B      | 1d       | C     | -     |
| 9A      | 2m       | -     | E m   |
| 9B      | 2d       | G     | -     |
| 10A     | 3m       | -     | B m   |
| 10B     | 3d       | D     | -     |
| 11A     | 4m       | -     | F# m  |
| 11B     | 4d       | A     | -     |
| 12A     | 5m       | -     | Db m  |
| 12B     | 5d       | E     | -     |

## Troubleshooting

### Database Locked
Close Rekordbox before accessing the database.

### Key Extraction (RB 6.6.5+)
Rekordbox encrypts the database key. pyrekordbox needs to extract it:
```python
from pyrekordbox import Rekordbox6Database
db = Rekordbox6Database()  # Auto-extracts key
```

If this fails, see: https://github.com/dylanljones/pyrekordbox/discussions/97

### Path Encoding
XML paths are URL-encoded. Decode with:
```python
from urllib.parse import unquote
actual_path = unquote(track.Location.replace("file://localhost", ""))
```
