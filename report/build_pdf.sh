#!/bin/sh
# Renders report/report.html to report/report.pdf with headless Google Chrome (macOS path).
cd "$(dirname "$0")"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
"$CHROME" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=report.pdf "file://$PWD/report.html"
