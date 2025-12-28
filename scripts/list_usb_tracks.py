#!/usr/bin/env python3
"""
List all tracks on a Rekordbox USB export.
Usage: python list_usb_tracks.py /Volumes/USB_NAME [--csv output.csv]
"""

import sys
import os
import csv
from pathlib import Path
import argparse

def list_usb_tracks(usb_path: str, output_csv: str = None):
    """List all tracks on USB with metadata."""

    try:
        from pyrekordbox.pdb import RekordboxPdb
    except ImportError:
        print("Error: pyrekordbox not installed. Run: pip install pyrekordbox")
        sys.exit(1)

    # Find the export.pdb file
    pdb_path = Path(usb_path) / "PIONEER" / "rekordbox" / "export.pdb"

    if not pdb_path.exists():
        print(f"Error: Could not find export.pdb")
        print(f"Looked in: {pdb_path}")
        sys.exit(1)

    print(f"Reading USB database: {pdb_path}")
    print("-" * 80)

    try:
        pdb = RekordboxPdb(str(pdb_path))
    except Exception as e:
        print(f"Error reading database: {e}")
        sys.exit(1)

    tracks_data = []

    for track in pdb.get_tracks():
        title = getattr(track, 'title', 'Unknown') or 'Unknown'
        artist = getattr(track, 'artist', 'Unknown') or 'Unknown'

        # BPM is stored as tempo * 100
        tempo = getattr(track, 'tempo', 0) or 0
        bpm = tempo / 100 if tempo else 0

        key = getattr(track, 'key', '') or ''
        rating = getattr(track, 'rating', 0) or 0
        genre = getattr(track, 'genre', '') or ''
        comment = getattr(track, 'comment', '') or ''

        tracks_data.append({
            'title': title,
            'artist': artist,
            'bpm': f"{bpm:.1f}" if bpm else "",
            'key': key,
            'rating': rating,
            'genre': genre,
            'comment': comment
        })

    # Sort by artist, then title
    tracks_data.sort(key=lambda x: (x['artist'].lower(), x['title'].lower()))

    # Output
    if output_csv:
        with open(output_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['title', 'artist', 'bpm', 'key', 'rating', 'genre', 'comment'])
            writer.writeheader()
            writer.writerows(tracks_data)
        print(f"\n✅ Exported {len(tracks_data)} tracks to {output_csv}")
    else:
        # Print to console
        print(f"{'Title':<40} {'Artist':<25} {'BPM':<8} {'Key':<5} {'Rating'}")
        print("=" * 90)
        for t in tracks_data:
            stars = "★" * t['rating'] if t['rating'] else ""
            print(f"{t['title'][:39]:<40} {t['artist'][:24]:<25} {t['bpm']:<8} {t['key']:<5} {stars}")

        print(f"\nTotal: {len(tracks_data)} tracks")

    return tracks_data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="List tracks on Rekordbox USB")
    parser.add_argument("usb_path", help="Path to USB drive (e.g., /Volumes/USB_NAME)")
    parser.add_argument("--csv", help="Output to CSV file", dest="output_csv")

    args = parser.parse_args()

    if not os.path.exists(args.usb_path):
        print(f"Error: Path does not exist: {args.usb_path}")
        sys.exit(1)

    list_usb_tracks(args.usb_path, args.output_csv)
