# DDLC web port (static)

Ren'Py 7.8.7 WebAssembly port of Doki Doki Literature Club with a Game BIOS (press Return in the first 5 s).
Open the page and the game starts: no password, no upload.

The game data is stored as `game.zip.part000..002` (GitHub's 100 MB file limit) listed in `game.parts.json`.
A small loader in `index.html` downloads the parts and joins them in the browser at launch.

**This is a plain static site**, so anything you host it on serves the DDLC game files to anyone who has the URL.
Keep this repo private and do not publish it with GitHub Pages or any public host.

Run locally: `node serve.js` (or `start.sh` / `start.bat`) -> http://localhost:8042, or any static server that serves `.wasm` as `application/wasm`.

Doki Doki Literature Club is by Team Salvato. Port by emr09.
