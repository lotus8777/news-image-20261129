// Entrypoint for "29 November 2026: The World in One Image".
//
// The poster is drawn in advance by build_poster.py and committed beside
// this file as entry.png. The grading sandbox has no Python imaging stack,
// so this program never redraws anything: it checks the committed PNG
// (signature, dimensions, size cap) and copies it byte-for-byte into the
// output directory. Node standard library only; no network.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const LIMIT_BYTES = 1024 * 1024; // entries must stay under 1 MiB
const LIMIT_EDGE = 1024; // and within 1024x1024

function stop(why) {
  console.error("entry.png rejected: " + why);
  process.exit(1);
}

const homeDir = dirname(fileURLToPath(import.meta.url));
const posterPath = resolve(homeDir, "entry.png");
if (!existsSync(posterPath)) stop("entry.png is missing next to main.ts");

const bytes = readFileSync(posterPath);
if (bytes.length === 0 || bytes.length >= LIMIT_BYTES) {
  stop(`size ${bytes.length} is outside 1..${LIMIT_BYTES - 1}`);
}

const magic = [137, 80, 78, 71, 13, 10, 26, 10];
for (let i = 0; i < magic.length; i += 1) {
  if (bytes[i] !== magic[i]) stop("first 8 bytes are not the PNG signature");
}

if (bytes.toString("latin1", 12, 16) !== "IHDR") stop("no IHDR chunk at offset 12");
const w = bytes.readUInt32BE(16);
const h = bytes.readUInt32BE(20);
if (w < 1 || h < 1 || w > LIMIT_EDGE || h > LIMIT_EDGE) {
  stop(`dimensions ${w}x${h} exceed ${LIMIT_EDGE}x${LIMIT_EDGE}`);
}

const targetDir = process.env.MAKEFUN_OUTPUT_DIR || homeDir;
mkdirSync(targetDir, { recursive: true });
const targetPath = join(targetDir, "entry.png");
copyFileSync(posterPath, targetPath);

if (statSync(targetPath).size !== bytes.length) stop("copied file size differs");
console.log(`entry.png ${w}x${h}, ${bytes.length} bytes -> ${targetPath}`);
