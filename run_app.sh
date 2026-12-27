#!/usr/bin/env bash
# Linux and Mac launcher (run_app.bat is the Windows one).
# The first run is slower because it makes the environment and installs the packages.
set -e
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    python3 -m venv .venv
fi
.venv/bin/python -m pip install -q -r requirements.txt
.venv/bin/python -m streamlit run app.py
