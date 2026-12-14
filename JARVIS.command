#!/bin/bash
# Double-click to start JARVIS on macOS. Sets up .venv the first time.
cd "$(dirname "$0")" || exit 1

if [ ! -x .venv/bin/python ]; then
  echo "First run: setting up JARVIS (takes a few minutes)..."
  python3 -m venv .venv || { echo "Could not create .venv"; read -r; exit 1; }
  .venv/bin/pip install -r requirements.txt || { echo "Install failed"; read -r; exit 1; }
fi

.venv/bin/python main.py
