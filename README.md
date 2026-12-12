# MKV/MOV to MP4 video converter script

## DESCRIPTION

A script to convert MOV and MKV videos and records to mp4.

- Designed to run in the shell,  
- Has support of Python threading model,  
- Supports MKV and MOV files  
- Python 3 or greater is required.  

The idea behind the script is driven by a lack of MKV support on apple devices such as iPhones or AppleTV.  
Target is to be able to watch Plex movie using AppleTV app and be able to convert MOV recordings to MP4.  

MP4 and MKV are just containers; the video stream usually is MPEG, so it is relatively easy to convert MKV or MOV to MP4  
  
The script is designed to run on a personal laptop, since modern home NAS devices do not have much processing power.  
  
## USAGE

  Run the script targeting mkv/mov file or folder with mkv/mov.

```bash
/{PATH}/mkv_to_mp4_batch.py '/{PATH}/video.mkv'
```

  or mkv dir

```bash
/{PATH}/mkv_to_mp4_batch.py '/{PATH TO DIR WITH .mkv}'
```

Script uses threads; the thread worker number is currently set to 4. You can adjust using the `thread_workers_max` variable in the main block.  
There are several script run parameters, all of which have default options, so press ENTER for automatic detection of video container parameters.


# DASH (webm) to MP4 batch downloader

## DESCRIPTION

`dash-to-mp4.py` downloads a list of episodes published as DASH (`manifest.mpd`) and creates an mp4 for each one.

- Reads a JSON list of episodes (see format below),
- Parses each MPD and picks the VP9 1080p video plus the English and Russian audio tracks,
- ffmpeg downloads the streams and muxes them: video is copied as is, audio is encoded to AAC 192k, the English track is the default,
- Output follows [Plex TV naming conventions](https://support.plex.tv/articles/naming-and-organizing-your-tv-show-files/) (see `lib/helper_plex.py`),
- Downloads several episodes in parallel (3 workers, see `MAX_WORKERS` in the script),
- Skips episodes that already exist, so it is safe to re-run after a failure. Files are written as `.part` and renamed only when complete,
- Uses the bundled ffmpeg from `ffmpeg/bin/`. Python 3 is required.

## USAGE

```bash
/{PATH}/dash-to-mp4.py /path/to/episodes.json [output_dir] [--show "Show Name"]
```

| Parameter | Required | Description |
|-----------|----------|-------------|
| `json_path` | yes | JSON file with the episode list |
| `output_dir` | no | Download folder. Default: a folder next to the JSON, named after the JSON file (without extension) |
| `--show` | no | Show name used in folder and file names. Default: JSON file name with underscores replaced by spaces |

The script lists the files it is going to create and asks `Proceed? [y/N]` before starting.

### JSON format

```json
[
  {"season": 1, "episode": 1, "name": "The Burger", "year": 2025, "url": "https://example.com/releases/show/the-burger/manifest.mpd"}
]
```

`year` is the episode release year (optional). Seasons can span several years, so the show year used in the Plex folder and file names (`Show Name (Year)`) is the earliest `year` found in the file. If no entry has a year, it is omitted.

### Output structure

```text
episodes/                                   <- named after episodes.json
└── Show Name (2025)/
    └── Season 01/
        └── Show Name (2025) - s01e01 - The Burger.mp4
```

### Example

```bash
./dash-to-mp4.py ~/Downloads/The_Wonderfully_Weird_World_of_Gumball.json
```
