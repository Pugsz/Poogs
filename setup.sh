#!/usr/bin/env bash
# One-time setup. Creates a venv, installs deps, downloads the Chromium browser.
set -euo pipefail

cd "$(dirname "$0")"

if [ ! -d .venv ]; then
    echo ">> Creating virtual environment in .venv"
    python3 -m venv .venv
fi

echo ">> Upgrading pip / setuptools / wheel"
./.venv/bin/pip install --upgrade pip setuptools wheel >/dev/null

echo ">> Installing py_lead_generation and dependencies"
./.venv/bin/pip install -e . >/dev/null

echo ">> Installing Playwright Chromium browser (may take a minute)"
./.venv/bin/playwright install chromium

echo
echo "Done. Run:"
echo "  ./leads \"dentists\" \"Brooklyn NY\""
echo "or:"
echo "  ./.venv/bin/python find_leads.py \"dentists\" \"Brooklyn NY\""
