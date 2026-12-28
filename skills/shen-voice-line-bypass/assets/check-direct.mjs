#!/usr/bin/env node
// ☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass
// Copyright (c) 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
// Trademark / brand: SHΞN™ · Strategist: SHΞЯVIN™
// Proprietary source; see repository LICENSE. Keep this notice intact.
//
// Check whether Google's Generative Language API is reachable directly from
// this network. Prints DIRECT_OK (exit 0) or DIRECT_BLOCKED (exit 1).
// Never prints the API key.
import fs from "node:fs";
import path from "node:path";

const keyFile = process.env.VOICE_GEMINI_KEY_FILE ||
  path.join(process.env.HOME || "", ".config", "opencode", "voice-bridge", "gemini.key");
let key = (process.env.GEMINI_API_KEY || "").trim();
if (!key) {
  try { key = fs.readFileSync(keyFile, "utf8").trim(); } catch {}
}
if (!key) {
  console.error("DIRECT_BLOCKED no Gemini key file");
  process.exit(2);
}
try {
  const r = await fetch("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1", {
    headers: { "x-goog-api-key": key },
    signal: AbortSignal.timeout(8000),
  });
  if (r.status === 200) {
    console.log("DIRECT_OK");
    process.exit(0);
  }
  const text = await r.text();
  console.error(`DIRECT_BLOCKED status=${r.status} type=${r.headers.get("content-type") || "?"} body=${text.slice(0, 120).replace(/\s+/g, " ")}`);
  process.exit(1);
} catch (e) {
  console.error(`DIRECT_BLOCKED ${e.name}: ${e.message}`);
  process.exit(1);
}
