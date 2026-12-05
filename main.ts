// news-image-20261205 — entry program (Node 22, standard library only).
// The image is drawn by draw.py into entry.png beside this file; this program
// copies it to the output directory the grader provides. No network, no
// randomness: the same repository always produces the same bytes.
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from "node:fs";
import { closeSync, fstatSync, openSync, readSync } from "node:fs";
import { join } from "node:path";

const ENTRY = new URL("./entry.png", import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
copyFileSync(ENTRY, join(OUT_DIR, "entry.png"));

// The gate's limits (PNG or JPEG, at most 1 MiB, at most 1024x1024). The gate
// refuses a picture past them, not this program, which copies it either way;
// these lines name on stderr each limit entry.png is past, so a local run
// shows it before anyone submits.
for (const line of gateNotes(ENTRY, { maxBytes: 1048576, maxSide: 1024 })) {
  console.error(line);
}

/** One line per gate limit the picture at `file` breaks, or none. */
function gateNotes(file: URL, limits: { maxBytes: number; maxSide: number }): string[] {
  const fd = openSync(file, "r");
  let size: number;
  let head: Buffer;
  try {
    size = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(size, 4 * 1024 * 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }
  const name = file.pathname.slice(file.pathname.lastIndexOf("/") + 1);
  const dims = readDims(head);
  const problems: string[] = [];
  if (size > limits.maxBytes) {
    problems.push(`picture cap: ${name} is ${size.toLocaleString("en-US")} bytes (max ${limits.maxBytes.toLocaleString("en-US")})`);
  }
  if (dims === null) {
    problems.push(`picture: ${name} is neither a PNG nor a JPEG whose size can be read`);
  } else if (dims.w > limits.maxSide || dims.h > limits.maxSide) {
    problems.push(`picture cap: ${name} is ${dims.w}x${dims.h} pixels (max ${limits.maxSide}x${limits.maxSide})`);
  }
  if (problems.length === 0) return [];
  const facts = dims === null ? `${size.toLocaleString("en-US")} bytes` : `${size.toLocaleString("en-US")} bytes, ${dims.w}x${dims.h} pixels`;
  return [`main.ts: copied ${name} (${facts}), but the gate refuses it:`, ...problems.map((p) => `  ${p}`)];
}

/** Width and height from a PNG IHDR or a JPEG frame header, else null. */
function readDims(b: Uint8Array): { w: number; h: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && pngSig.every((v, i) => b[i] === v) && String.fromCharCode(...b.subarray(12, 16)) === "IHDR") {
    return { w: u32(16), h: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const m = b[at + 1]!;
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return { w: u16(at + 7), h: u16(at + 5) };
    else if (m === 0xd9 || m === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
