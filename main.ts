// Copy the pre-rendered front page to the grader's output directory.
//
// The image is drawn ahead of time by draw_entry.py (Pillow, no network)
// and shipped in this repository as entry.png. This program only checks
// that the file is a whole PNG and copies it byte for byte, so the two
// graded runs produce identical output.

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;

const here = join(fileURLToPath(import.meta.url), "..");
const source = join(here, "entry.png");
const targetDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!targetDir) {
  throw new Error("MAKEFUN_OUTPUT_DIR is not set");
}

const bytes = readFileSync(source);
if (bytes.length > MAX_BYTES) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
}
if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png does not start with the PNG signature");
}
if (statSync(source).size !== bytes.length) {
  throw new Error("entry.png changed size while being read");
}

const dest = join(targetDir, "entry.png");
copyFileSync(source, dest);
console.log(`copied entry.png (${bytes.length} bytes) to ${dest}`);
