#!/usr/bin/env python3
"""
Export a Rekordbox playlist to CSV.
Usage: python export_playlist.py --xml rekordbox.xml --playlist "My Playlist" --output playlist.csv
"""

import sys
import csv
import argparse
from pathlib import Path

def export_playlist(xml_path: str, playlist_name: str = None, output_path: str = None):
    """Export playlist from Rekordbox XML to CSV."""

    try:
        from pyrekordbox import RekordboxXml
    except ImportError:
        print("Error: pyrekordbox not installed. Run: pip install pyrekordbox")
        sys.exit(1)

    if not Path(xml_path).exists():
        print(f"Error: XML file not found: {xml_path}")
        sys.exit(1)

    print(f"Reading XML: {xml_path}")

    try:
        xml = RekordboxXml(xml_path)
    except Exception as e:
        print(f"Error reading XML: {e}")
        sys.exit(1)

    # Get all playlists
    playlists = list(xml.get_playlists())

    if not playlist_name:
        # List available playlists
        print("\nAvailable playlists:")
        for p in playlists:
            name = getattr(p, 'Name', 'Unknown')
            count = getattr(p, 'Entries', 0)
            print(f"  • {name} ({count} tracks)")
        print("\nUse --playlist 'Name' to export a specific playlist")
        return

    # Find the requested playlist
    target_playlist = None
    for p in playlists:
        if getattr(p, 'Name', '') == playlist_name:
            target_playlist = p
            break

    if not target_playlist:
        print(f"Error: Playlist '{playlist_name}' not found")
        print("\nAvailable playlists:")
        for p in playlists:
            print(f"  • {getattr(p, 'Name', 'Unknown')}")
        sys.exit(1)

    # Get tracks in playlist
    tracks_data = []
    all_tracks = {getattr(t, 'TrackID', None): t for t in xml.get_tracks()}

    playlist_entries = getattr(target_playlist, 'PlaylistEntries', []) or []

    for entry in playlist_entries:
        track_id = getattr(entry, 'TrackID', None)
        if track_id and track_id in all_tracks:
            track = all_tracks[track_id]
            tracks_data.append({
                'title': getattr(track, 'Name', '') or '',
                'artist': getattr(track, 'Artist', '') or '',
                'album': getattr(track, 'Album', '') or '',
                'bpm': getattr(track, 'AverageBpm', '') or '',
                'key': getattr(track, 'Tonality', '') or '',
                'genre': getattr(track, 'Genre', '') or '',
                'rating': getattr(track, 'Rating', 0) or 0,
                'duration': getattr(track, 'TotalTime', 0) or 0,
                'location': getattr(track, 'Location', '') or ''
            })

    if not tracks_data:
        print(f"No tracks found in playlist '{playlist_name}'")
        return

    # Output
    if output_path:
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['title', 'artist', 'album', 'bpm', 'key', 'genre', 'rating', 'duration', 'location'])
            writer.writeheader()
            writer.writerows(tracks_data)
        print(f"\n✅ Exported {len(tracks_data)} tracks to {output_path}")
    else:
        # Print to console
        print(f"\nPlaylist: {playlist_name} ({len(tracks_data)} tracks)")
        print("=" * 80)
        for i, t in enumerate(tracks_data, 1):
            bpm_str = f"{float(t['bpm']):.1f}" if t['bpm'] else "---"
            print(f"{i:3}. {t['title'][:40]:<40} {t['artist'][:25]:<25} {bpm_str}")

    return tracks_data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export Rekordbox playlist to CSV")
    parser.add_argument("--xml", required=True, help="Path to rekordbox.xml")
    parser.add_argument("--playlist", help="Playlist name to export (omit to list all)")
    parser.add_argument("--output", help="Output CSV file path")

    args = parser.parse_args()
    export_playlist(args.xml, args.playlist, args.output)
