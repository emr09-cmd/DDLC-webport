DDLC web build (private, built from your own copy of DDLC 1.1.1)

RUN
  Browsers will not run this from a double-clicked file. Start a local server:
    Windows:  double-click serve.bat     (needs Python 3)
    Mac/Linux: sh serve.sh
  then open http://localhost:8042/ in Chrome, Edge, Firefox or Safari.
  The first load unpacks about 200 MB; allow some seconds.
  Sound starts after your first click or key press (browser rule).

SAVES AND PROGRESS
  Saves, settings and game progress live in this browser profile (IndexedDB), per address
  (localhost:8042). Page refreshes keep them. Clearing site data erases them.

GAME FOLDER (bottom-right button)
  The original game creates, reads and deletes real files next to the game. A browser cannot
  touch your computer, so the game uses a small virtual folder inside the browser instead.
  The "Game folder" panel lets you open or delete those files (including the character files
  the story asks you to delete). "Reinstall" erases all saves and restores everything.

"CLOSING" THE GAME
  When the game quits itself, you get a black screen; click it to start the game again.

NOT AVAILABLE IN A BROWSER
  The original on Windows checks your running processes and your Windows user name. A browser
  cannot do either, so those checks are skipped.

LICENSE
  Contains Team Salvato's DDLC assets. Per their IP guidelines do not host or redistribute
  this build publicly or put it on any app store. Keep it for your own use.

GAME BIOS
---------
On every start a black screen shows "Press ENTER to enter setup" for 5 seconds.
Press Return to open the BIOS (Up/Down select, Left/Right change, Enter apply,
Esc saves and boots). Settings: browser FPS counter (FPS / frame ms / memory
overlay), pause audio when tab hidden, fullscreen, text speed, auto-forward delay,
skip unseen text, transitions, music/SFX volume, boot prompt length (5/3/1 s),
port credit toggle, request persistent storage, open game folder, restore defaults.
It also shows system info (renderer, window size, CPU threads, JS heap, audio state).
