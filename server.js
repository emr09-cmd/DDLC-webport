#!/usr/bin/env node
/* DDLC web port - private host.
 * Zero-dependency Node server. Every file, including the game data, is served ONLY to a browser that has logged in
 * with the password. The password is checked on the server, so the game files are not reachable by URL without it.
 *
 *   public/     Ren'Py web engine + page (contains no DDLC data)
 *   data/game.zip   the converted DDLC game data (never commit this to a public repo)
 *   password.txt    or env DDLC_PASSWORD
 */
const http = require("http"), fs = require("fs"), path = require("path"), crypto = require("crypto");
const ROOT = __dirname, PUB = path.join(ROOT, "public"), DATA = path.join(ROOT, "data");
const PORT = parseInt(process.env.PORT || "8042", 10), HOST = process.env.HOST || "0.0.0.0";

function readPassword() {
  if (process.env.DDLC_PASSWORD) return process.env.DDLC_PASSWORD;
  try { return fs.readFileSync(path.join(ROOT, "password.txt"), "utf8").trim(); } catch (e) { return ""; }
}
const PASSWORD = readPassword();
if (!PASSWORD) { console.error("No password set. Put one in password.txt or set DDLC_PASSWORD."); process.exit(1); }
require("./join-data.js")(DATA);
if (!fs.existsSync(path.join(DATA, "game.zip"))) { console.error("data/game.zip is missing (the converted DDLC game data)."); process.exit(1); }

// Session secret persists across restarts so logins stay valid.
const secretFile = path.join(DATA, ".secret");
let SECRET;
try { SECRET = fs.readFileSync(secretFile); } catch (e) { SECRET = crypto.randomBytes(32); try { fs.writeFileSync(secretFile, SECRET, { mode: 0o600 }); } catch (e2) {} }
const sha = (s) => crypto.createHash("sha256").update(s).digest();
const PW_HASH = sha(PASSWORD);
const sign = (v) => crypto.createHmac("sha256", SECRET).update(v).digest("hex");
const YEAR = 365 * 24 * 3600;
function makeCookie(secure) {
  const exp = Math.floor(Date.now() / 1000) + YEAR, v = exp + "." + sign("ddlc:" + exp);
  return "ddlc_auth=" + v + "; Path=/; HttpOnly; SameSite=Lax; Max-Age=" + YEAR + (secure ? "; Secure" : "");
}
function authed(req) {
  const m = /(?:^|;\s*)ddlc_auth=(\d+)\.([0-9a-f]{64})/.exec(req.headers.cookie || "");
  if (!m) return false;
  const good = sign("ddlc:" + m[1]);
  return Number(m[1]) > Date.now() / 1000 && crypto.timingSafeEqual(Buffer.from(m[2]), Buffer.from(good));
}
const isHttps = (req) => (req.headers["x-forwarded-proto"] || "").split(",")[0] === "https" || !!req.socket.encrypted;

// crude per-IP brute-force limit: 8 failures / 5 min
const fails = new Map();
function limited(ip) { const now = Date.now(), a = (fails.get(ip) || []).filter((t) => now - t < 300000); fails.set(ip, a); return a.length >= 8; }

const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".wasm": "application/wasm", ".data": "application/octet-stream",
  ".zip": "application/zip", ".txt": "text/plain", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".ico": "image/x-icon" };

const LOGIN = (msg) => `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Login</title>
<body style="margin:0;background:#000;color:#fff;font:16px sans-serif;display:flex;align-items:center;justify-content:center;height:100vh;text-align:center">
<form method="post" action="/login"><p>Password</p><input name="password" type="password" autofocus style="padding:8px"> <button>Enter</button>
<p style="color:#f88;min-height:1.2em">${msg || ""}</p></form></body>`;

function sendFile(req, res, file) {
  fs.stat(file, (err, st) => {
    if (err || !st.isFile()) { res.writeHead(404); return res.end("Not found"); }
    const type = MIME[path.extname(file).toLowerCase()] || "application/octet-stream";
    const h = { "Content-Type": type, "Accept-Ranges": "bytes", "Cache-Control": "private, max-age=3600", "X-Content-Type-Options": "nosniff" };
    let start = 0, end = st.size - 1, code = 200;
    const r = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || "");
    if (r && (r[1] || r[2])) {
      if (r[1]) { start = +r[1]; if (r[2]) end = Math.min(+r[2], end); } else { start = Math.max(0, st.size - +r[2]); }
      if (start > end || start >= st.size) { res.writeHead(416, { "Content-Range": "bytes */" + st.size }); return res.end(); }
      code = 206; h["Content-Range"] = "bytes " + start + "-" + end + "/" + st.size;
    }
    h["Content-Length"] = end - start + 1;
    res.writeHead(code, h);
    if (req.method === "HEAD") return res.end();
    fs.createReadStream(file, { start, end }).pipe(res);
  });
}

http.createServer((req, res) => {
  const ip = (req.headers["x-forwarded-for"] || req.socket.remoteAddress || "").split(",")[0].trim();
  const url = new URL(req.url, "http://x"); let p = decodeURIComponent(url.pathname);

  if (p === "/login") {
    if (req.method === "POST") {
      if (limited(ip)) { res.writeHead(429, { "Content-Type": "text/html; charset=utf-8" }); return res.end(LOGIN("Too many attempts, wait a few minutes.")); }
      let body = ""; req.on("data", (c) => { body += c; if (body.length > 4096) req.destroy(); });
      req.on("end", () => {
        const pw = new URLSearchParams(body).get("password") || "";
        if (crypto.timingSafeEqual(sha(pw), PW_HASH)) { res.writeHead(303, { "Set-Cookie": makeCookie(isHttps(req)), Location: "/" }); return res.end(); }
        fails.get(ip).push(Date.now());
        res.writeHead(401, { "Content-Type": "text/html; charset=utf-8" }); res.end(LOGIN("Wrong password"));
      });
      return;
    }
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }); return res.end(LOGIN(""));
  }
  if (!authed(req)) {
    // not logged in: nothing but the login page is ever served
    if (req.method === "GET" && (p === "/" || p === "/index.html")) { res.writeHead(302, { Location: "/login" }); return res.end(); }
    res.writeHead(401, { "Content-Type": "text/plain" }); return res.end("Unauthorized");
  }
  if (p === "/logout") { res.writeHead(303, { "Set-Cookie": "ddlc_auth=; Path=/; Max-Age=0", Location: "/login" }); return res.end(); }
  if (p === "/") p = "/index.html";
  if (p === "/game.zip") return sendFile(req, res, path.join(DATA, "game.zip"));
  const file = path.normalize(path.join(PUB, p));
  if (!file.startsWith(PUB + path.sep)) { res.writeHead(403); return res.end("Forbidden"); }
  sendFile(req, res, file);
}).listen(PORT, HOST, () => console.log("DDLC web port on http://" + (HOST === "0.0.0.0" ? "localhost" : HOST) + ":" + PORT));
