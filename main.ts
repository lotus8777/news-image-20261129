// Entrypoint for "Sunday 29 November 2026: The World in One Day".
//
// The broadsheet poster is drawn ahead of time by build_poster.py and
// committed next to this file as entry.png. The grading sandbox has no
// Python imaging stack, so this program never redraws anything: it checks
// the committed PNG (signature, dimensions, size cap) and copies it
// byte-for-byte into the output directory. Node standard library only;
// no network access.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024; // entries must stay under 1 MiB
const MAX_EDGE = 1024; // and within 1024x1024

function fail(why) {
  console.error("entry.png rejected: " + why);
  process.exit(1);
}

const here = dirname(fileURLToPath(import.meta.url));
const posterPath = resolve(here, "entry.png");
if (!existsSync(posterPath)) fail("entry.png is missing next to main.ts");

const data = readFileSync(posterPath);
if (data.length === 0 || data.length >= MAX_BYTES) {
  fail(`size ${data.length} is outside 1..${MAX_BYTES - 1}`);
}

const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
for (let i = 0; i < PNG_MAGIC.length; i += 1) {
  if (data[i] !== PNG_MAGIC[i]) fail("first 8 bytes are not the PNG signature");
}

if (data.toString("latin1", 12, 16) !== "IHDR") fail("no IHDR chunk at offset 12");
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width < 1 || height < 1 || width > MAX_EDGE || height > MAX_EDGE) {
  fail(`dimensions ${width}x${height} exceed ${MAX_EDGE}x${MAX_EDGE}`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR || here;
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, "entry.png");
copyFileSync(posterPath, outPath);

if (statSync(outPath).size !== data.length) fail("copied file size differs");
console.log(`entry.png ${width}x${height}, ${data.length} bytes -> ${outPath}`);
