#!/usr/bin/env node
/* Joins data/game.zip.part000, .part001, ... into data/game.zip (GitHub limits files to 100 MB, so the data is stored in parts). */
const fs = require("fs"), path = require("path");
module.exports = function join(dir) {
  const out = path.join(dir, "game.zip");
  if (fs.existsSync(out)) return true;
  const parts = fs.readdirSync(dir).filter((f) => /^game\.zip\.part\d+$/.test(f)).sort();
  if (!parts.length) return false;
  const tmp = out + ".tmp", fd = fs.openSync(tmp, "w");
  for (const p of parts) fs.writeSync(fd, fs.readFileSync(path.join(dir, p)));
  fs.closeSync(fd); fs.renameSync(tmp, out);
  console.log("Joined " + parts.length + " parts into data/game.zip");
  return true;
};
if (require.main === module) { if (!module.exports(path.join(__dirname, "data"))) { console.error("No data parts found."); process.exit(1); } }
