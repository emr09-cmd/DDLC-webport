#!/bin/sh
# Rebuild the web version from project/ using the Ren'Py 7.8.7 SDK (+ web support).
set -e
SDK="${1:-/home/claude/sdk/renpy-7.8.7-sdk}"
HERE="$(cd "$(dirname "$0")" && pwd)"
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy "$SDK/renpy.sh" "$SDK/launcher" web_build "$HERE/project" --destination "$HERE/web" >/dev/null
python3 - "$HERE" <<'PY'
import sys, io, os
here = sys.argv[1]
page = os.path.join(here, "web", "index.html")
html = io.open(page, encoding="utf-8").read()
add = io.open(os.path.join(here, "shell.html"), encoding="utf-8").read()
io.open(page, "w", encoding="utf-8").write(html.replace("</body>", add + "</body>", 1))
PY
rm -f "$HERE/web.zip"
