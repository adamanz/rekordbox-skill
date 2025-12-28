#!/usr/bin/env python3
"""
Check USB export for tracks missing BPM, key, or analysis.
Usage: python check_usb_analysis.py /Volumes/USB_NAME
"""

import sys
import os
from pathlib import Path

def check_usb_analysis(usb_path: str):
    """Check all tracks on USB for missing analysis data."""

    try:
        from pyrekordbox.pdb import RekordboxPdb
    except ImportError:
        print("Error: pyrekordbox not installed. Run: pip install pyrekordbox")
        sys.exit(1)

    # Find the export.pdb file
    pioneer_path = Path(usb_path) / "PIONEER" / "rekordbox"
    pdb_path = pioneer_path / "export.pdb"

    if not pdb_path.exists():
        # Try alternate location
        pdb_path = Path(usb_path) / "PIONEER" / "rekordbox" / "export.pdb"
        if not pdb_path.exists():
            print(f"Error: Could not find export.pdb at {pioneer_path}")
            print("Make sure this is a valid Rekordbox USB export.")
            sys.exit(1)

    print(f"Reading USB database: {pdb_path}")
    print("-" * 60)

    try:
        pdb = RekordboxPdb(str(pdb_path))
    except Exception as e:
        print(f"Error reading database: {e}")
        sys.exit(1)

    # Track issues
    missing_bpm = []
    missing_key = []
    zero_bpm = []
    total_tracks = 0

    for track in pdb.get_tracks():
        total_tracks += 1
        title = getattr(track, 'title', 'Unknown')
        artist = getattr(track, 'artist', 'Unknown')

        # BPM is stored as tempo * 100 in PDB format
        tempo = getattr(track, 'tempo', 0) or 0
        bpm = tempo / 100 if tempo else 0

        key = getattr(track, 'key', None)

        track_info = f"{title} - {artist}"

        if bpm == 0:
            zero_bpm.append(track_info)
        elif not tempo:
            missing_bpm.append(track_info)

        if not key:
            missing_key.append(track_info)

    # Report results
    print(f"\nTotal tracks on USB: {total_tracks}")
    print("=" * 60)

    if zero_bpm:
        print(f"\n⚠️  Tracks with BPM = 0 (need re-analysis): {len(zero_bpm)}")
        for t in zero_bpm[:10]:  # Show first 10
            print(f"   • {t}")
        if len(zero_bpm) > 10:
            print(f"   ... and {len(zero_bpm) - 10} more")

    if missing_bpm:
        print(f"\n❌ Tracks missing BPM: {len(missing_bpm)}")
        for t in missing_bpm[:10]:
            print(f"   • {t}")
        if len(missing_bpm) > 10:
            print(f"   ... and {len(missing_bpm) - 10} more")

    if missing_key:
        print(f"\n🔑 Tracks missing Key: {len(missing_key)}")
        for t in missing_key[:10]:
            print(f"   • {t}")
        if len(missing_key) > 10:
            print(f"   ... and {len(missing_key) - 10} more")

    # Summary
    issues_count = len(zero_bpm) + len(missing_bpm) + len(missing_key)
    if issues_count == 0:
        print("\n✅ All tracks have BPM and Key analysis!")
    else:
        print(f"\n📊 Summary: {issues_count} issues found across {total_tracks} tracks")
        print("\nTo fix: Open Rekordbox, select tracks, right-click → Analyze Track")

    return {
        'total': total_tracks,
        'zero_bpm': zero_bpm,
        'missing_bpm': missing_bpm,
        'missing_key': missing_key
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python check_usb_analysis.py /Volumes/USB_NAME")
        print("\nExample: python check_usb_analysis.py /Volumes/PIONEER")
        sys.exit(1)

    usb_path = sys.argv[1]
    if not os.path.exists(usb_path):
        print(f"Error: Path does not exist: {usb_path}")
        sys.exit(1)

    check_usb_analysis(usb_path)
