#!/bin/bash
set -euo pipefail

# Only run in remote (Claude Code on the web) environments
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

echo '{"async": true, "asyncTimeout": 300000}'

cd "${CLAUDE_PROJECT_DIR:-$(dirname "$(realpath "$0")")/../..}"

# Install Python dependencies
pip install -r requirements.txt

# Start the FastAPI server in the background
uvicorn main:app --host 0.0.0.0 --port 8080 --reload &

# Start the ppng.io tunnel (exposes localhost:8080 via piping server relay)
sleep 3
python3 tunnel.py >> /tmp/tunnel.log 2>&1 &
sleep 2
# Print the tunnel URL
grep -o 'https://ppng.io/[^ ]*_page' /tmp/tunnel.log | tail -1
