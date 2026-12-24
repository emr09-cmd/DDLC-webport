#!/usr/bin/env node
/* Tiny local static server (no password, no dependencies): node serve.js [port] -> http://localhost:8042 */
const http = require("http"), fs = require("fs"), path = require("path");
const port = +process.argv[2] || 8042, root = __dirname;
const T = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".wasm": "application/wasm", ".json": "application/json", ".txt": "text/plain" };
http.createServer((q, r) => {
  let p = decodeURIComponent(new URL(q.url, "http://x").pathname); if (p === "/") p = "/index.html";
  const f = path.normalize(path.join(root, p));
  if (!f.startsWith(root + path.sep) || /(^|[\\/])\./.test(path.relative(root, f))) { r.writeHead(403); return r.end(); }
  fs.stat(f, (e, s) => { if (e || !s.isFile()) { r.writeHead(404); return r.end("Not found"); }
    r.writeHead(200, { "Content-Type": T[path.extname(f)] || "application/octet-stream", "Content-Length": s.size }); fs.createReadStream(f).pipe(r); });
}).listen(port, () => console.log("http://localhost:" + port));
