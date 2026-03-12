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
