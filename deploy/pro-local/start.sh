#!/bin/bash
set -euo pipefail

repo="/Users/mesay/AI/VoiceStudio"
exec "$repo/.venv/bin/python" "$repo/deploy/pro-local/start.py"
