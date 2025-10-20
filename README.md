# Seincast Podcast Downloader

A Python script to crawl and download all episodes of the Seincast podcast from their Libsyn website.

## Features

- **Automatic Discovery**: Crawls the website to find all available monthly archives
- **Episode Metadata**: Extracts episode titles, numbers, dates, and descriptions
- **Resume Downloads**: Skips already downloaded files
- **Progress Tracking**: Shows download progress and logs all activities
- **Error Handling**: Robust error handling with retry logic
- **Data Export**: Saves episode metadata to JSON for reference

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python seincast_downloader.py
```

### Dry Run Mode (Catalog Only)

To see what episodes are available without downloading them:

```bash
python seincast_downloader.py --dry-run
```

This will:
- Crawl all archive pages
- Catalog all available episodes
- Save episode metadata to `episodes_data.json`
- Skip the actual download process

### Custom Download Directory

```bash
python seincast_downloader.py --download-dir /path/to/custom/directory
```

### Command Line Options

- `--dry-run`: Catalog episodes without downloading them
- `--download-dir DIR`: Specify custom download directory (default: seincast_episodes)
- `--help`: Show help message

## Output

### Normal Mode
The script will:

1. Create a `seincast_episodes/` directory (or your custom directory)
2. Download all MP3 files with their original filenames from the website
3. Create a `episodes_data.json` file with metadata for all episodes
4. Generate a `seincast_download.log` file with detailed logging

### Dry Run Mode
The script will:

1. Create a `seincast_episodes/` directory (or your custom directory)
2. **Skip downloading** - only catalog available episodes
3. Create a `episodes_data.json` file with metadata for all episodes
4. Generate a `seincast_download.log` file with detailed logging

## File Structure

```
seincast_episodes/
├── Seincast_000_Introductions.mp3
├── Seincast_001_The_Seinfeld_Chronicles.mp3
├── Seincast_002_Male_Unbonding.mp3
├── ...
├── episodes_data.json
└── seincast_download.log
```

## Episode Data Format

The `episodes_data.json` file contains metadata for each episode:

```json
[
  {
    "title": "Seincast 001 - The Seinfeld Chronicles",
    "episode_number": 1,
    "episode_url": "https://seincast.libsyn.com/seincast-001-the-seinfeld-chronicles",
    "mp3_url": "http://traffic.libsyn.com/seincast/Seincast001_The_Seinfeld_Chronicles.mp3",
    "date": "2014-07-05",
    "filename": "Seincast_001_The_Seinfeld_Chronicles.mp3"
  }
]
```

## Important Notes

- **Respectful Crawling**: The script includes delays between requests to be respectful to the server
- **Resume Capability**: If the download is interrupted, you can run the script again and it will skip already downloaded files
- **Storage Space**: Ensure you have sufficient disk space (episodes can be 50-100MB each)
- **Terms of Service**: Please respect the podcast's terms of service and use downloaded content responsibly

## Troubleshooting

### Common Issues

1. **Network Errors**: The script includes retry logic, but persistent network issues may require manual intervention
2. **Permission Errors**: Ensure you have write permissions in the download directory
3. **Missing Episodes**: Some episodes may not be available or may have different URL structures

### Logs

Check the `seincast_download.log` file for detailed information about the download process, including any errors or warnings.

## Legal Notice

This script is for personal use only. Please respect copyright laws and the podcast's terms of service. The Seincast podcast is owned by its creators, and this tool is provided for educational purposes.
