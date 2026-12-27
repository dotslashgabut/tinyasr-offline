#!/bin/sh
# Start TinyASR offline on Linux or macOS. Extra options go to serve.py, e.g. ./start.sh --port 9000
cd "$(dirname "$0")" || exit 1
PY=$(command -v python3 || command -v python) || { echo "Python 3.9 or newer is required."; exit 1; }
exec "$PY" serve.py "$@"
