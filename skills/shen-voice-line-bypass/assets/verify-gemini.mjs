#!/usr/bin/env node
// ☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass
// Copyright (c) 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
// Trademark / brand: SHΞN™ · Strategist: SHΞЯVIN™
// Proprietary source; see repository LICENSE. Keep this notice intact.
//
// Verify the Gemini Live backend used by the gateway: mints an ephemeral token
// (direct or through cf-relay.json), opens the constrained WebSocket, waits for
// setupComplete, and optionally checks that a delegate toolCall is returned.
// Never prints the API key or ephemeral token.
import fs from "node:fs";
import path from "node:path";

const DIR = process.env.VOICE_DIR || path.join(process.env.HOME || "", ".config", "opencode", "voice-bridge");
const keyFile = process.env.VOICE_GEMINI_KEY_FILE || path.join(DIR, "gemini.key");
const relayFile = process.env.VOICE_GEMINI_RELAY_CONFIG || path.join(DIR, "cf-relay.json");
const MODEL = process.env.VOICE_GEMINI_MODEL || "gemini-3.8-live";
const FULL_MODEL = MODEL.startsWith("models/") ? MODEL : `models/${MODEL}`;
const DO_TOOL_TEST = process.argv.includes("--tool-test");

let apiKey = (process.env.GEMINI_API_KEY || "").trim();
if (!apiKey) {
  try { apiKey = fs.readFileSync(keyFile, "utf8").trim(); } catch {}
}
if (!apiKey) {
  console.error("FAIL: no Gemini key (set GEMINI_API_KEY or install gemini.key)");
  process.exit(2);
}

function loadRelay() {
  try {
    const c = JSON.parse(fs.readFileSync(relayFile, "utf8"));
    if (c.url && c.secret && c.ws_url) {
      return {
        mintUrl: `${String(c.url).replace(/\/+$/, "")}/${c.secret}/v1alpha/auth_tokens`,
        wsUrl: `${String(c.ws_url).replace(/\/+$/, "")}/${c.secret}/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContentConstrained`,
      };
    }
  } catch {}
  return null;
}

const relay = loadRelay();
const mintUrl = relay ? relay.mintUrl : "https://generativelanguage.googleapis.com/v1alpha/auth_tokens";
const setup = {
  model: FULL_MODEL,
  generationConfig: {
    responseModalities: ["AUDIO"],
    speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName: "Aoede" } } },
  },
  systemInstruction: {
    parts: [{ text: "You are OpenCode voice. For any request about files, the project, or the device, you MUST call the delegate tool with a self-contained request. Never answer such requests yourself." }],
  },
  inputAudioTranscription: {},
  outputAudioTranscription: {},
  tools: [{
    functionDeclarations: [
      {
        name: "delegate",
        description: "Delegate the user's request to the OpenCode coding session.",
        parametersJsonSchema: {
          type: "object",
          additionalProperties: false,
          properties: { text: { type: "string" } },
          required: ["text"],
        },
      },
      {
        name: "end_voice_session",
        description: "End the call when the user explicitly asks to hang up.",
        parametersJsonSchema: { type: "object", additionalProperties: false, properties: {} },
      },
    ],
  }],
};

let mintResp;
try {
  mintResp = await fetch(mintUrl, {
    method: "POST",
    headers: { "content-type": "application/json", "x-goog-api-key": apiKey },
    body: JSON.stringify({ uses: 1, bidiGenerateContentSetup: setup }),
    signal: AbortSignal.timeout(15000),
  });
} catch (e) {
  console.error(`FAIL: auth_tokens request failed: ${e.name}: ${e.message}`);
  process.exit(1);
}
const mintText = await mintResp.text();
if (!mintResp.ok) {
  console.error(`FAIL: auth_tokens HTTP ${mintResp.status} relay=${Boolean(relay)}: ${mintText.slice(0, 260).replace(/\s+/g, " ")}`);
  process.exit(1);
}
let mintJson;
try { mintJson = JSON.parse(mintText); } catch { console.error("FAIL: auth_tokens non-JSON response"); process.exit(1); }
if (!mintJson.name) { console.error("FAIL: auth_tokens missing name"); process.exit(1); }
console.log(`mint: ok relay=${Boolean(relay)}`);

let WS = globalThis.WebSocket;
if (!WS) {
  try { WS = (await import("ws")).default; } catch {
    console.error("FAIL: no WebSocket implementation (Node 22+ or install ws)");
    process.exit(1);
  }
}
const wsBase = relay ? relay.wsUrl : "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContentConstrained";
let ws;
try { ws = new WS(`${wsBase}?access_token=${encodeURIComponent(mintJson.name)}`); }
catch (e) { console.error(`FAIL: WebSocket create failed: ${e.message}`); process.exit(1); }

const on = (name, fn) => {
  if (typeof ws.on === "function") ws.on(name, fn);
  else ws.addEventListener(name, fn);
};
const asText = async (data) => {
  if (typeof data === "string") return data;
  if (data && typeof data.text === "function") return await data.text();
  if (data instanceof ArrayBuffer) return Buffer.from(data).toString("utf8");
  if (ArrayBuffer.isView(data)) return Buffer.from(data.buffer, data.byteOffset, data.byteLength).toString("utf8");
  return String(data);
};

let done = false;
const finish = (code, message) => {
  if (done) return;
  done = true;
  if (message) console.log(message);
  clearTimeout(timer);
  try { ws.close(); } catch {}
  setTimeout(() => process.exit(code), 150);
};
const timer = setTimeout(() => finish(1, "FAIL: timeout waiting for Gemini response"), 20000);

on("open", () => {
  // The token already carries systemInstruction/tools; model-only setup is enough.
  ws.send(JSON.stringify({ setup: { model: FULL_MODEL } }));
});
on("message", async (evOrData) => {
  let data = evOrData;
  if (evOrData && typeof evOrData === "object" && "data" in evOrData && !ArrayBuffer.isView(evOrData) && !(evOrData instanceof ArrayBuffer)) {
    data = evOrData.data;
  }
  let msg;
  try { msg = JSON.parse(await asText(data)); } catch { return; }
  if (msg.error) {
    finish(1, `FAIL: Gemini error ${JSON.stringify(msg.error).slice(0, 260)}`);
    return;
  }
  if (msg.setupComplete) {
    console.log("ws: setupComplete");
    if (!DO_TOOL_TEST) { finish(0, "OK: setup complete (run with --tool-test to verify delegate toolCall)"); return; }
    ws.send(JSON.stringify({
      clientContent: {
        turns: [{ role: "user", parts: [{ text: "Please call the delegate tool with text ping." }] }],
        turnComplete: true,
      },
    }));
    return;
  }
  if (msg.toolCall) {
    const calls = msg.toolCall.functionCalls || [];
    const names = calls.map((c) => c.name);
    if (names.includes("delegate")) finish(0, `OK: toolCall delegate returned (${names.join(",")})`);
    return;
  }
  if (msg.serverContent && msg.serverContent.turnComplete && DO_TOOL_TEST) {
    finish(1, "FAIL: model completed a turn without calling delegate");
  }
});
on("error", (e) => finish(1, `FAIL: WebSocket error: ${e && e.message ? e.message : "unknown"}`));
on("close", (e) => {
  if (!done) finish(1, `FAIL: WebSocket closed before verification (${e && e.code ? e.code : "?"})`);
});
