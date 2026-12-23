Patch kit: rebuild the web version from your own DDLC 1.1.1 files.
 1. Get Ren'Py 7.8.7 SDK and its web package (renpy.org/dl/7.8.7): unpack the web zip into the SDK folder.
 2. Make project/ with game/ and characters/ copied from DDLC-1.1.1-pc, then copy this kit's project/game files over it.
 3. sh build.sh /path/to/renpy-7.8.7-sdk   -> output in web/
Changes: web_port.rpy (persistent virtual folder, file checks, quit/reopen, effect fix), no-op singleton.py, stub subprocess.py, shell.html (Game folder panel).

NOTE: web/game.zip (the converted DDLC game data) is intentionally NOT in this repo.
DDLC's assets are copyrighted by Team Salvato and may not be redistributed publicly.
Build it yourself from your own copy of DDLC using the steps above.
