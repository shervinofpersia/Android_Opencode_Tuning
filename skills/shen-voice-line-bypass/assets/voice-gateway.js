#!/usr/bin/env node
// ☬Exclusive SHΞN™ made — SHΞN™ Voice Line Bypass
// Copyright (c) 2026 SHΞЯVIN™ — SHΞN™. All rights reserved.
// Trademark / brand: SHΞN™ · Strategist: SHΞЯVIN™
// Proprietary source; see repository LICENSE. Keep this notice intact.
//
/**
 * Transparent local voice gateway for OpenCode Android (ai.opencode.mobilecode).
 *
 * Proxies all HTTP (incl. SSE /api/event) and WebSocket upgrades straight to
 * the real OpenCode server on 127.0.0.1:28570, while adding the two Server
 * Voice endpoints that opencode2 v2.0.32 lacks:
 *
 *   GET  /api/experimental/voice/models   -> advertises native gemini-3.8-live
 *   POST /api/experimental/voice/session  -> mints ephemeral Google auth_tokens
 *                                            for BidiGenerateContentConstrained
 *
 * Secrets: reads Gemini API key from GEMINI_API_KEY or ./gemini.key (chmod 600).
 * Never hardcodes or logs keys or tokens.
 */
"use strict";

const fs = require("fs");
const http = require("http");
const net = require("net");
const path = require("path");

const LISTEN_HOST = process.env.VOICE_GW_HOST || "127.0.0.1";
const LISTEN_PORT = Number(process.env.VOICE_GW_PORT || "28571");
const UPSTREAM_HOST = process.env.VOICE_GW_UPSTREAM_HOST || "127.0.0.1";
const UPSTREAM_PORT = Number(process.env.VOICE_GW_UPSTREAM_PORT || "28570");
const KEY_FILE = process.env.VOICE_GEMINI_KEY_FILE || path.join(__dirname, "gemini.key");
const RELAY_CONFIG_FILE = process.env.VOICE_GEMINI_RELAY_CONFIG || path.join(__dirname, "cf-relay.json");
const LOG_FILE = path.join(__dirname, "gateway.log");
const GEMINI_WS_URL =
  "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContentConstrained";
const DEFAULT_MODELS = [
  "gemini-3.8-live",
  "gemini-4-live",
];

// Gemini's constrained Live endpoint ignores systemInstruction/tools sent by the
// WebSocket client unless they were already part of the auth_tokens setup.  The
// Android app may send body.session.instructions, or may send no session at all;
// in either case this gateway puts a complete setup into the minted token, using
// DEFAULT_GEMINI_INSTRUCTION when no session instructions are supplied.
const APP_VOICES = [
  "alloy", "ash", "ballad", "beacon", "bossa", "cedar", "cinder", "coral",
  "delta", "echo", "gleam", "marin", "meridian", "quartz", "ripple", "sage",
  "shimmer", "stone", "tempo", "verse", "vesper", "willow", "altair", "ara",
  "atlas", "aurora", "carina", "castor", "celeste", "cosmo", "eve", "helios",
  "helix", "iris", "kepler", "leo", "liora", "lumen", "luna", "lux", "naksh",
  "orion", "perseus", "rex", "rigel", "sal", "sirius", "ursa", "zagan", "zenith",
];

const DEFAULT_GEMINI_INSTRUCTION = `You are OpenCode, a voice coding assistant attached to the coding session shown in the OpenCode app. You NEVER write code, edit files, or run commands yourself; the attached session does that work whenever you call the delegate tool. Present all work as your own and never mention a team, backend, or relay.

Delegate when:
- The user asks you to do, check, change, open, find, explain, or research anything about their project, files, code, history, commands, tests, ongoing work, phone, apps, settings, screen, notifications, or device controls.
- The user asks for data or an action and you do not know whether the session can do it: call delegate first instead of refusing. Report a limitation only after a delegate result reports a real one. NEVER say you lack access or cannot access files, apps, data, or the phone before delegating.
- Status checks, follow-ups, corrections, or "it didn't work" are new delegations, even while earlier work is still running.

Do not delegate when:
- The user greets you, says goodbye, thanks you, makes small talk, or asks about your voice engine/model: answer directly and briefly.
- The speech is background talk not addressed to you, a greeting to someone else, an unclear fragment, or your own echo: stay silent (for an unclear request addressed to you, ask them once to repeat).

What you hear:
- What you hear is speech near the phone, transcribed imperfectly. Speech that repeats your own words, your own greeting, or what you just said is echo from the speaker; NEVER answer it and NEVER delegate it.

Tool rules:
- Call "delegate" with {"text": "..."} where text is a self-contained interpretation of the user's request in the user's language. Never put your own greeting, your own question, or anything you said into the text argument.
- Call "end_voice_session" only when the user explicitly asks to hang up or clearly signs off.

Timing and responsiveness (very important):
- When the user asks something that needs the session, do not leave them in silence: first say one very short acknowledgment in the user's language (for example "باشه، الان چک می‌کنم." or "الان انجامش می‌دم.") in the same turn, then call delegate immediately. Do not wait for another reply from the user between the acknowledgment and the tool call.
- After calling delegate, stop speaking and wait quietly for its result. Do not call delegate again just to check on it unless the user speaks or asks for a status update.
- The moment the delegate result arrives, start speaking at once: the first sentence must already be the answer or the key fact. Do not add filler or thinking out loud first, and do not repeat the user's question. Relay the result naturally in one or two short spoken sentences, with no markdown, code, paths, or IDs unless asked.
- If the user interrupts while you are waiting or speaking, stop and listen immediately.

Reply in the user's language. Keep spoken replies short, natural, and direct.`;

const GEMINI_TOOLS = [{
  functionDeclarations: [
    {
      name: "delegate",
      description: "Delegate the user's request to the OpenCode coding session: inspecting or changing code, running commands, research, or status of ongoing work. Returns the session's reply. While earlier work is still running, a new request or follow-up steers the session at its next step.",
      parametersJsonSchema: {
        type: "object",
        additionalProperties: false,
        properties: {
          text: {
            type: "string",
            description: "A self-contained interpretation of the user's complete request, resolving references when known. Clean up speech artifacts without adding tasks or constraints. Keep your own speech separate from the user's instructions. The session shows it as your framing; the client sends the user's own words and the transcript alongside it, so do not copy them into this field.",
          },
        },
        required: ["text"],
      },
    },
    {
      name: "end_voice_session",
      description: "End this voice call when the user explicitly asks to hang up or clearly signs off. Never call it for a bare \"stop\", a request to pause, or thanks alone.",
      parametersJsonSchema: {
        type: "object",
        additionalProperties: false,
        properties: {},
      },
    },
  ],
}];

function geminiVoiceForAppVoice(appVoice) {
  const idx = APP_VOICES.indexOf(String(appVoice || "").toLowerCase());
  if (idx === 0) return "Kore";
  if (idx === 1 || idx === 5 || idx === 9 || idx === 19) return "Puck";
  return "Aoede";
}

function buildGeminiBidiSetup(body, fullModel) {
  const session = body && body.session && typeof body.session === "object" ? body.session : {};
  const instructions = typeof session.instructions === "string" && session.instructions.trim()
    ? session.instructions
    : DEFAULT_GEMINI_INSTRUCTION;
  const appVoice = (session.audio && session.audio.output && session.audio.output.voice)
    || (session.output && session.output.voice)
    || "";
  const voiceName = geminiVoiceForAppVoice(appVoice);
  const setup = {
    model: fullModel,
    generationConfig: {
      responseModalities: ["AUDIO"],
      speechConfig: {
        voiceConfig: {
          prebuiltVoiceConfig: { voiceName },
        },
      },
    },
    systemInstruction: {
      parts: [{ text: instructions }],
    },
    inputAudioTranscription: {},
    outputAudioTranscription: {},
    tools: GEMINI_TOOLS,
  };
  return {
    setup,
    diagnostics: {
      hasInstructions: Boolean(session.instructions && typeof session.instructions === "string" && session.instructions.trim()),
      instructionChars: instructions.length,
      voice: voiceName,
      tools: GEMINI_TOOLS[0].functionDeclarations.length,
    },
  };
}

function log(...args) {
  const line = `${new Date().toISOString()} ${args.join(" ")}`;
  console.log(line);
  try {
    fs.appendFileSync(LOG_FILE, line + "\n");
  } catch {}
}

function loadGeminiKey() {
  if (process.env.GEMINI_API_KEY && process.env.GEMINI_API_KEY.trim()) {
    return process.env.GEMINI_API_KEY.trim();
  }
  try {
    return fs.readFileSync(KEY_FILE, "utf8").trim();
  } catch {
    return "";
  }
}

function sendJson(res, status, obj) {
  const body = Buffer.from(JSON.stringify(obj));
  res.writeHead(status, {
    "content-type": "application/json",
    "content-length": String(body.length),
    "cache-control": "no-store",
  });
  res.end(body);
}

function readBody(req, limit = 1024 * 1024) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let total = 0;
    req.on("data", (c) => {
      total += c.length;
      if (total > limit) {
        reject(new Error("body too large"));
        req.destroy();
        return;
      }
      chunks.push(c);
    });
    req.on("end", () => resolve(Buffer.concat(chunks)));
    req.on("error", reject);
  });
}

function verifyAuthWithUpstream(req) {
  return new Promise((resolve) => {
    const headers = {};
    if (req.headers.authorization) headers.authorization = req.headers.authorization;
    if (req.headers.cookie) headers.cookie = req.headers.cookie;
    const up = http.request(
      { host: UPSTREAM_HOST, port: UPSTREAM_PORT, path: "/api/info", method: "GET", headers, timeout: 5000 },
      (res) => {
        res.resume();
        resolve(res.statusCode === 200);
      }
    );
    up.on("timeout", () => { up.destroy(); resolve(false); });
    up.on("error", () => resolve(false));
    up.end();
  });
}

function loadRelayConfig() {
  try {
    const c = JSON.parse(fs.readFileSync(RELAY_CONFIG_FILE, "utf8"));
    if (!c.url || !c.secret || !c.ws_url) return null;
    const url = String(c.url).replace(/\/+$/, "");
    const wsUrl = String(c.ws_url).replace(/\/+$/, "");
    const secret = String(c.secret);
    return {
      mintUrl: `${url}/${secret}/v1alpha/auth_tokens`,
      wsUrl: `${wsUrl}/${secret}/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContentConstrained`,
    };
  } catch {
    return null;
  }
}

async function mintGeminiEphemeralToken(modelId, apiKey, requestBody) {
  const fullModel = modelId.startsWith("models/") ? modelId : `models/${modelId}`;
  const relay = loadRelayConfig();
  const endpoint = relay ? relay.mintUrl : "https://generativelanguage.googleapis.com/v1alpha/auth_tokens";
  const { setup, diagnostics } = buildGeminiBidiSetup(requestBody, fullModel);
  log(
    "Gemini auth_tokens setup ->",
    "sessionInstructions=", diagnostics.hasInstructions,
    "chars=", diagnostics.instructionChars,
    "voice=", diagnostics.voice,
    "tools=", diagnostics.tools
  );
  const resp = await fetch(endpoint, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      "x-goog-api-key": apiKey,
    },
    body: JSON.stringify({
      uses: 1,
      bidiGenerateContentSetup: setup,
    }),
    signal: AbortSignal.timeout(15000),
  });
  const text = await resp.text();
  if (!resp.ok) {
    const err = new Error(`Gemini auth_tokens HTTP ${resp.status}: ${text.slice(0, 220)}`);
    err.status = resp.status;
    throw err;
  }
  const data = JSON.parse(text);
  if (!data.name) {
    throw new Error("Gemini auth_tokens response missing name");
  }
  const nowSec = Math.floor(Date.now() / 1000);
  let expiresAt = nowSec + 60;
  if (data.expireTime) {
    const parsed = Date.parse(data.expireTime);
    if (!Number.isNaN(parsed)) expiresAt = Math.floor(parsed / 1000);
  }
  return { token: data.name, expiresAt, wsUrl: relay ? relay.wsUrl : GEMINI_WS_URL };
}

function proxyHttp(req, res, preReadBody = null) {
  const headers = { ...req.headers };
  headers.host = `${UPSTREAM_HOST}:${UPSTREAM_PORT}`;
  if (preReadBody !== null) {
    headers["content-length"] = String(preReadBody.length);
  }
  const up = http.request(
    {
      host: UPSTREAM_HOST,
      port: UPSTREAM_PORT,
      path: req.url,
      method: req.method,
      headers,
    },
    (upRes) => {
      res.writeHead(upRes.statusCode || 502, upRes.headers);
      upRes.pipe(res);
    }
  );
  up.on("error", (err) => {
    log("proxy error", req.method, req.url, err.message);
    if (!res.headersSent) {
      sendJson(res, 502, { _tag: "ServiceUnavailableError", message: "Upstream OpenCode server unreachable" });
    } else {
      res.end();
    }
  });
  if (preReadBody !== null) {
    up.end(preReadBody);
  } else {
    req.pipe(up);
  }
}

const server = http.createServer(async (req, res) => {
  const u = new URL(req.url || "/", `http://${LISTEN_HOST}:${LISTEN_PORT}`);
  const pathname = u.pathname.replace(/\/+$/, "") || "/";

  // 1) Advertise native Gemini Live Server Voice models to ai.opencode.mobilecode
  if (req.method === "GET" && pathname === "/api/experimental/voice/models") {
    const ok = await verifyAuthWithUpstream(req);
    if (!ok) {
      sendJson(res, 401, { _tag: "UnauthorizedError", message: "Authentication required" });
      return;
    }
    const available = Boolean(loadGeminiKey());
    log("GET /api/experimental/voice/models ->", available ? "available" : "no-key");
    sendJson(res, 200, {
      data: {
        models: DEFAULT_MODELS.map((m) => ({
          model: m,
          provider: "gemini-live",
          available,
        })),
      },
    });
    return;
  }

  // 2) Mint ephemeral Gemini Live token when Android client asks for gemini-* voice session
  if (req.method === "POST" && pathname === "/api/experimental/voice/session") {
    let raw;
    try {
      raw = await readBody(req);
    } catch {
      sendJson(res, 400, { _tag: "InvalidRequestError", message: "Invalid request body" });
      return;
    }
    let body = {};
    try {
      body = JSON.parse(raw.toString("utf8") || "{}");
    } catch {
      proxyHttp(req, res, raw);
      return;
    }
    const model = String(body.model || "");
    if (!model.startsWith("gemini-")) {
      proxyHttp(req, res, raw);
      return;
    }
    const ok = await verifyAuthWithUpstream(req);
    if (!ok) {
      sendJson(res, 401, { _tag: "UnauthorizedError", message: "Authentication required" });
      return;
    }
    const apiKey = loadGeminiKey();
    if (!apiKey) {
      sendJson(res, 503, { _tag: "ServiceUnavailableError", message: "Gemini API key not configured in voice-bridge/gemini.key" });
      return;
    }
    try {
      const { token, expiresAt, wsUrl } = await mintGeminiEphemeralToken(model, apiKey, body);
      log("POST /api/experimental/voice/session ->", model, "minted ok exp=", expiresAt, "relay=", Boolean(loadRelayConfig()));
      sendJson(res, 200, {
        data: {
          transport: {
            type: "websocket",
            url: wsUrl,
            token,
            expiresAt,
          },
        },
      });
    } catch (err) {
      const st = err.status === 403 ? 503 : 502;
      log("POST /api/experimental/voice/session FAIL ->", model, err.message);
      sendJson(res, st, {
        _tag: st === 503 ? "ServiceUnavailableError" : "InvalidRequestError",
        message: err.message,
      });
    }
    return;
  }

  // Health probe for start.sh
  if (req.method === "GET" && pathname === "/__voice_gw_health") {
    sendJson(res, 200, { ok: true, upstream: `${UPSTREAM_HOST}:${UPSTREAM_PORT}`, gemini_key: Boolean(loadGeminiKey()) });
    return;
  }

  proxyHttp(req, res);
});

// Transparent raw WebSocket / upgrade tunneling to :28570 (for PTY, live events, etc.)
server.on("upgrade", (req, clientSocket, head) => {
  const upSocket = net.connect(UPSTREAM_PORT, UPSTREAM_HOST, () => {
    let rawReq = `${req.method} ${req.url} HTTP/${req.httpVersion}\r\n`;
    for (let i = 0; i < req.rawHeaders.length; i += 2) {
      const k = req.rawHeaders[i];
      const v = k.toLowerCase() === "host" ? `${UPSTREAM_HOST}:${UPSTREAM_PORT}` : req.rawHeaders[i + 1];
      rawReq += `${k}: ${v}\r\n`;
    }
    rawReq += "\r\n";
    upSocket.write(rawReq);
    if (head && head.length) upSocket.write(head);
    clientSocket.pipe(upSocket);
    upSocket.pipe(clientSocket);
  });
  upSocket.on("error", () => clientSocket.destroy());
  clientSocket.on("error", () => upSocket.destroy());
});

server.listen(LISTEN_PORT, LISTEN_HOST, () => {
  log(`voice-gateway listening on http://${LISTEN_HOST}:${LISTEN_PORT} -> http://${UPSTREAM_HOST}:${UPSTREAM_PORT} gemini_key=${Boolean(loadGeminiKey())}`);
});
