#!/usr/bin/env python3
"""
Find recently added tracks in Rekordbox library.
Usage: python recent_tracks.py --days 7
"""

import sys
import argparse
from datetime import datetime, timedelta

def find_recent_tracks(days: int = 7, check_analysis: bool = True):
    """Find tracks added to Rekordbox in the last N days."""

    try:
        from pyrekordbox import Rekordbox6Database
    except ImportError:
        print("Error: pyrekordbox not installed. Run: pip install pyrekordbox")
        sys.exit(1)

    print(f"Finding tracks added in the last {days} days...")
    print("-" * 60)

    try:
        db = Rekordbox6Database()
    except Exception as e:
        print(f"Error opening Rekordbox database: {e}")
        print("\nMake sure:")
        print("1. Rekordbox is closed")
        print("2. You have Rekordbox 6 installed")
        print("3. pyrekordbox can find the database")
        sys.exit(1)

    cutoff_date = datetime.now() - timedelta(days=days)
    recent_tracks = []
    missing_analysis = []

    for track in db.get_content():
        # Get date added
        date_added = getattr(track, 'DateAdded', None)

        if date_added:
            # Convert to datetime if needed
            if isinstance(date_added, str):
                try:
                    date_added = datetime.fromisoformat(date_added)
                except:
                    continue

            if date_added >= cutoff_date:
                title = getattr(track, 'Title', 'Unknown') or 'Unknown'
                artist = getattr(track, 'Artist', 'Unknown') or 'Unknown'
                bpm = getattr(track, 'BPM', 0) or 0
                key = getattr(track, 'Key', '') or ''

                track_info = {
                    'title': title,
                    'artist': artist,
                    'bpm': bpm,
                    'key': key,
                    'date_added': date_added
                }
                recent_tracks.append(track_info)

                # Check for missing analysis
                if check_analysis and (not bpm or bpm == 0 or not key):
                    missing_analysis.append(track_info)

    # Sort by date added (newest first)
    recent_tracks.sort(key=lambda x: x['date_added'], reverse=True)

    # Output
    print(f"\n📅 Tracks added in last {days} days: {len(recent_tracks)}")
    print("=" * 70)

    for t in recent_tracks:
        date_str = t['date_added'].strftime('%Y-%m-%d')
        bpm_str = f"{t['bpm']:.1f}" if t['bpm'] else "---"
        key_str = t['key'] or "---"
        print(f"{date_str}  {t['title'][:35]:<35} {t['artist'][:20]:<20} {bpm_str:<8} {key_str}")

    if missing_analysis:
        print(f"\n⚠️  Tracks needing analysis: {len(missing_analysis)}")
        for t in missing_analysis:
            issues = []
            if not t['bpm'] or t['bpm'] == 0:
                issues.append("BPM")
            if not t['key']:
                issues.append("Key")
            print(f"   • {t['title']} - {t['artist']} (missing: {', '.join(issues)})")

    return recent_tracks, missing_analysis


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Find recently added Rekordbox tracks")
    parser.add_argument("--days", type=int, default=7, help="Number of days to look back (default: 7)")
    parser.add_argument("--no-check", action="store_true", help="Skip analysis check")

    args = parser.parse_args()
    find_recent_tracks(args.days, check_analysis=not args.no_check)
