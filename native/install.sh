#!/bin/bash
set -e

EXT_ID="${1:?Usage: ./install.sh <extension-id>}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
HOST_PATH="$SCRIPT_DIR/downloader.py"
MANIFEST_DIR="$HOME/Library/Application Support/Google/Chrome/NativeMessagingHosts"

chmod +x "$HOST_PATH"
mkdir -p "$MANIFEST_DIR"

cat > "$MANIFEST_DIR/com.yt2mp3.downloader.json" << EOF
{
  "name": "com.yt2mp3.downloader",
  "description": "Downloads YouTube videos as MP3 to ~/Desktop/Beats via yt-dlp",
  "path": "$HOST_PATH",
  "type": "stdio",
  "allowed_origins": ["chrome-extension://$EXT_ID/"]
}
EOF

echo "✓ Native host installed for extension $EXT_ID"
echo "✓ Downloads will save to ~/Desktop/Beats"