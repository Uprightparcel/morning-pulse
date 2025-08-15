#!/usr/bin/env bash
# Start Morning Pulse (Streamlit) - macOS
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"
# If a virtualenv exists, activate it (optional)
if [ -f "venv/bin/activate" ]; then
  source "venv/bin/activate"
fi
python3 -m streamlit run app.py
