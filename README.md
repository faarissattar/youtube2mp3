# YouTube to MP3

A Chrome extension that downloads any YouTube video as an MP3 directly to `~/Desktop/Beats`, then automatically detects the **BPM** and **musical key** and renames the file — e.g. `Song Title [128bpm Am].mp3`.

## Features

- One-click download from any YouTube video page
- Progress bar notification during download
- BPM detection via [aubio](https://aubio.org/)
- Key detection via [librosa](https://librosa.org/) (Krumhansl-Schmuckler algorithm)
- Opens Finder and highlights the file when done

## Requirements

- macOS (tested on Apple Silicon)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp): `brew install yt-dlp`
- [ffmpeg](https://ffmpeg.org/): `brew install ffmpeg`
- Python 3 with dependencies: `pip3 install aubio numpy librosa`
- Google Chrome

## Installation

**1. Install the extension**

1. Go to `chrome://extensions`
2. Enable **Developer mode** (top right)
3. Click **Load unpacked** and select this folder

**2. Set up the native messaging host**

Copy your extension ID from `chrome://extensions`, then run:

```bash
cd native
chmod +x install.sh downloader.py
./install.sh <YOUR_EXTENSION_ID>
```

This registers the Python downloader as a native messaging host so Chrome can communicate with it.

## How it works

1. The popup detects the YouTube video URL and sends it to the background service worker
2. The background script connects to the native messaging host (`downloader.py`) via Chrome's native messaging API
3. `downloader.py` runs `yt-dlp` to download and convert the video to MP3
4. Progress is streamed back to Chrome and shown as a notification
5. After download, `ffmpeg` decodes 60 seconds of audio to raw PCM
6. aubio detects BPM from the PCM samples
7. librosa computes a chromagram and runs Krumhansl-Schmuckler key profiles to detect the musical key
8. The file is renamed with BPM and key, then revealed in Finder