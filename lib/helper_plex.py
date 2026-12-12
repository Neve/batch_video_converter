#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
  Version 0.0.1
  Library helper, builds Plex-style folder structure and file names for TV shows.
  https://support.plex.tv/articles/naming-and-organizing-your-tv-show-files/

  Resulting layout:
    <root>/Show Name (Year)/Season 01/Show Name (Year) - s01e01 - Episode Title.mp4

  Usage:
  from lib import helper_plex as Plex
  Plex.episode_path('/media/TV', 'Gumball', 1, 3, 'The Distance', '.mp4', year=2011)
"""

import os

_FORBIDDEN_CHARS = '/\\:*?"<>|'


def sanitize(text):
    """Replace characters that are not allowed in file names and trim the result."""
    cleaned = "".join("_" if c in _FORBIDDEN_CHARS else c for c in str(text))
    return " ".join(cleaned.split()).strip(" .")


def show_folder_name(show, year=None):
    """'Show Name (2011)' or 'Show Name' when the year is unknown."""
    show = sanitize(show)
    return f"{show} ({year})" if year else show


def season_folder_name(season):
    """'Season 01' (season 0 -> 'Season 00', Plex treats it as Specials)."""
    return f"Season {int(season):02d}"


def episode_file_name(show, season, episode, title, extension, year=None):  # pylint: disable=too-many-arguments,too-many-positional-arguments
    """'Show Name (2011) - s01e03 - Title.ext'. Title is optional."""
    if extension and not extension.startswith("."):
        extension = "." + extension
    name = f"{show_folder_name(show, year)} - s{int(season):02d}e{int(episode):02d}"
    title = sanitize(title) if title else ""
    if title:
        name += f" - {title}"
    return name + (extension or "")


def episode_path(root, show, season, episode, title, extension, year=None, create_dirs=False):  # pylint: disable=too-many-arguments,too-many-positional-arguments
    """Full Plex path for an episode; create_dirs=True creates the show/season folders."""
    folder = os.path.join(root, show_folder_name(show, year), season_folder_name(season))
    if create_dirs:
        os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, episode_file_name(show, season, episode, title, extension, year))
