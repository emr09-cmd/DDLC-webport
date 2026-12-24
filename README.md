# DDLC web port – private host

Ren'Py 7.8.7 WebAssembly port of Doki Doki Literature Club with a Game BIOS (press Return in the first 5 s).
Flow: open site -> password -> game loads and runs -> main menu. No upload, no file picker.

## Why a server, not GitHub Pages
GitHub Pages only serves static files. A password page there is client-side, so anyone could still download the game
files directly by URL. This project therefore ships a tiny Node server (`server.js`, no dependencies) that checks the password
on the server and refuses to send *any* file (page, engine or game data) without a valid login cookie.
The DDLC data is stored in `data/game.zip.part000..` (GitHub's 100 MB file limit). **This repo must stay private**; never make it public or publish it with Pages.

## Run it (anywhere with Node 18+)
1. `git clone` this private repo. The server joins the data parts into `data/game.zip` on first start (or run `node join-data.js`).
2. Put your password in `password.txt` (or set `DDLC_PASSWORD`).
3. `node server.js` (or `start.sh` / `start.bat`) -> http://localhost:8042 (`PORT` env var changes the port).

## Host it online
Needs something that runs Node and can hold ~210 MB: a VPS (Hetzner, DigitalOcean, ...), Fly.io/Railway with a volume, etc.
- Clone the repo (or copy the folder, with `password.txt`) to the server, run `node server.js` (systemd/pm2/Docker).
- Put HTTPS in front (the login cookie is marked Secure when `X-Forwarded-Proto: https`): see `Caddyfile.example`.
- Docker: `docker build -t ddlc . && docker run -d -p 8042:8042 -v $PWD/data:/app/data -v $PWD/password.txt:/app/password.txt ddlc`
- Login is remembered for a year per browser. `/logout` clears it. 8 wrong attempts per 5 min per IP are blocked.

Doki Doki Literature Club is by Team Salvato. Port by emr09.
