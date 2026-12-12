#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# pylint: disable=invalid-name  # module name is the CLI name (dash-to-mp4.py)
"""
  Batch DASH (webm) -> MP4 downloader/converter.

  Reads a JSON list of episodes:
    [{"season": 1, "episode": 1, "name": "The Burger", "year": 2025,
      "url": ".../manifest.mpd"}, ...]
  For each one it parses the MPD, picks VP9 1080p video + English and Russian
  audio, and lets ffmpeg download them and mux into an mp4
  (video copied, audio re-encoded to AAC 192k).

  Usage:
  dash-to-mp4.py /path/to/episodes.json [/path/to/output_dir] [--show "Name"]

  Files are placed using Plex naming conventions (lib/helper_plex.py):
    <output_dir>/Show Name (Year)/Season 01/Show Name (Year) - s01e01 - Title.mp4
  Default output dir: <json dir>/<json file name without extension>/
  Default show name: the json file name, underscores replaced with spaces.
"""

import os
import sys
import subprocess
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import concurrent.futures
from datetime import datetime
import json
import argparse

from lib import helper_plex as Plex

MAX_WORKERS = 8
VIDEO_SUFFIX = "vp9_1080.webm"
MPD_NS = {"d": "urn:mpeg:dash:schema:mpd:2011"}
FFMPEG = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "ffmpeg", "bin", "ffmpeg")


def parse_mpd(manifest_url):
    """Return (video_url, english_audio_url, russian_audio_url) for a manifest URL."""
    request = urllib.request.Request(manifest_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        root = ET.fromstring(response.read())

    video = None
    audio = {}
    for adaptation in root.findall(".//d:AdaptationSet", MPD_NS):
        content_type = adaptation.get("contentType")
        for rep in adaptation.findall("d:Representation", MPD_NS):
            base = rep.find("d:BaseURL", MPD_NS)
            if base is None or not base.text:
                continue
            resource = urllib.parse.urljoin(manifest_url, base.text.strip())
            if content_type == "video" and resource.endswith(VIDEO_SUFFIX):
                video = resource
            elif content_type == "audio" and adaptation.get("lang") in ("en", "ru"):
                audio[adaptation.get("lang")] = resource

    if not video:
        raise ValueError("1080p VP9 video not found in MPD")
    if "en" not in audio or "ru" not in audio:
        raise ValueError("English or Russian soundtrack not found in MPD")
    return video, audio["en"], audio["ru"]


def plex_path(item, show, year, output_dir, create_dirs=False):
    """Plex-style full mp4 path for an episode item."""
    return Plex.episode_path(output_dir, show, item["season"], item["episode"],
                             item["name"], ".mp4", year=year, create_dirs=create_dirs)


def process_episode(item, show, year, output_dir):
    """Download + convert one episode. Returns (file_name, status)."""
    mp4_path = plex_path(item, show, year, output_dir, create_dirs=True)
    file_name = os.path.basename(mp4_path)
    tmp_path = mp4_path + ".part"

    if os.path.exists(mp4_path) and os.path.getsize(mp4_path) > 0:
        print(f"  SKIP: {file_name} already exists")
        return file_name, "skipped"

    try:
        video, english, russian = parse_mpd(item["url"])
    except (OSError, ET.ParseError, ValueError) as err:  # network / XML / missing streams
        print(f"  ERROR: {file_name}: {err}")
        return file_name, "failed"

    print(f"  START: {file_name}")
    cmd = [
        FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
        "-i", video, "-i", english, "-i", russian,
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-metadata:s:a:0", "language=eng", "-metadata:s:a:0", "title=English",
        "-metadata:s:a:1", "language=rus", "-metadata:s:a:1", "title=Russian - TheDoctorTeam",
        "-disposition:a:0", "default", "-disposition:a:1", "0",
        "-movflags", "+faststart",
        "-f", "mp4", tmp_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False,
                            stdin=subprocess.DEVNULL)
    if result.returncode != 0:
        print(f"  ERROR: {file_name}: ffmpeg failed\n{result.stderr.strip()}")
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        return file_name, "failed"

    os.replace(tmp_path, mp4_path)  # only complete files get the final name
    print(f"  DONE:  {file_name}")
    return file_name, "done"


def load_episodes(json_path):
    """Read the episode list from the json file."""
    with open(json_path, encoding="utf-8") as json_file:
        episodes = json.load(json_file)
    if not episodes:
        sys.exit("  FATAL: the episode list is empty")
    return episodes


def show_year(episodes):
    """Plex needs one show year for all episodes: the earliest "year" in the json."""
    years = [item["year"] for item in episodes if item.get("year")]
    return min(years) if years else None


def run_batch(episodes, show, year, output_dir):
    """Process all episodes in parallel and print the summary."""
    start_time = datetime.now()
    print(f"  INFO: The Thread worker number is: {MAX_WORKERS}")
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        results = list(executor.map(
            lambda item: process_episode(item, show, year, output_dir), episodes))

    for status in ("done", "skipped", "failed"):
        names = [n for n, s in results if s == status]
        print(f"  {status.upper()}: {len(names)}")
        if status == "failed":
            for name in names:
                print(f"    {name}")
    print(f"Duration: {datetime.now() - start_time}")


def main():
    """Parse arguments, show the plan, ask for confirmation and run the batch."""
    parser = argparse.ArgumentParser(
        description="Batch download DASH episodes and create Plex-named mp4 files")
    parser.add_argument("json_path", help="JSON list of episodes")
    parser.add_argument("output_dir", nargs="?",
                        help="download folder (default: folder next to the json, named after it)")
    parser.add_argument("--show", help="show name (default: json file name)")
    args = parser.parse_args()

    json_path = os.path.abspath(args.json_path)
    if not os.path.isfile(json_path):
        sys.exit(f"  FATAL: {json_path} does not exist or is not a file")
    if not os.path.isfile(FFMPEG):
        sys.exit(f"  FATAL: ffmpeg not found at {os.path.abspath(FFMPEG)}")

    episodes = load_episodes(json_path)
    json_stem = os.path.splitext(json_path)[0]
    show = args.show or os.path.basename(json_stem).replace("_", " ")
    year = show_year(episodes)
    output_dir = os.path.abspath(args.output_dir) if args.output_dir else json_stem

    print(f"  INFO: {len(episodes)} episodes -> {output_dir}")
    for item in episodes:
        print(f"  {os.path.relpath(plex_path(item, show, year, output_dir), output_dir)}")
    if input("  Proceed? [y/N]: ").strip().lower() != "y":
        sys.exit("  Cancelled.")

    run_batch(episodes, show, year, output_dir)


if __name__ == "__main__":
    main()
