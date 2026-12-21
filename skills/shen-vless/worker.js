
import { connect } from 'cloudflare:sockets';

const a = '__SHEN_UUID__';
const b = '__SHEN_PATH__';

const c = (() => {
  const hex = String(a).replace(/-/g, '');
  const out = new Uint8Array(16);
  for (let i = 0; i < 16; i++) out[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
  return out;
})();

function d(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
  return diff === 0;
}

function e(a, b) {
  if (!a.length) return b;
  const out = new Uint8Array(a.length + b.length);
  out.set(a, 0);
  out.set(b, a.length);
  return out;
}

async function f(data) {
  if (typeof Blob !== 'undefined' && data instanceof Blob) data = await data.arrayBuffer();
  if (data instanceof ArrayBuffer) return new Uint8Array(data);
  if (ArrayBuffer.isView(data)) return new Uint8Array(data.buffer, data.byteOffset, data.byteLength);
  if (typeof data === 'string') return new TextEncoder().encode(data);
  return null;
}

function g(buf) {
  if (buf.length < 18) return null;
  if (buf[0] !== 0) return { error: true };
  if (!d(buf.subarray(1, 17), c)) return { error: true };

  let off = 18 + buf[17];
  if (buf.length < off + 4) return null;

  const cmd = buf[off++];
  const port = (buf[off] << 8) | buf[off + 1];
  off += 2;
  const atyp = buf[off++];

  let address;
  if (atyp === 1) {
    if (buf.length < off + 4) return null;
    address = `${buf[off]}.${buf[off + 1]}.${buf[off + 2]}.${buf[off + 3]}`;
    off += 4;
  } else if (atyp === 2) {
    if (buf.length < off + 1) return null;
    const len = buf[off++];
    if (buf.length < off + len) return null;
    address = new TextDecoder().decode(buf.subarray(off, off + len));
    off += len;
  } else if (atyp === 3) {
    if (buf.length < off + 16) return null;
    const parts = [];
    for (let i = 0; i < 8; i++) {
      parts.push(((buf[off + i * 2] << 8) | buf[off + i * 2 + 1]).toString(16));
    }
    address = parts.join(':');
    off += 16;
  } else {
    return { error: true };
  }

  if (cmd !== 1) return { error: true };

  return { port, address, payload: buf.subarray(off) };
}

function h(ws, early) {
  let acc = new Uint8Array(0);
  let remote = null;
  let remoteWriter = null;
  let closed = false;

  const shutdown = () => {
    if (closed) return;
    closed = true;
    try { remoteWriter?.releaseLock?.(); } catch {}
    try { remote?.close?.(); } catch {}
    try { ws.close(); } catch {}
  };

  async function feed(chunk) {
    if (closed || !chunk || !chunk.length) return;
    if (remote) {
      try { await remoteWriter.write(chunk); }
      catch { shutdown(); }
      return;
    }
    acc = e(acc, chunk);
    const parsed = g(acc);
    if (parsed === null) return;
    if (parsed.error) { shutdown(); return; }
    acc = new Uint8Array(0);
    try {
      remote = connect({ hostname: parsed.address, port: parsed.port });
      remoteWriter = remote.writable.getWriter();
      ws.send(new Uint8Array([0, 0]));
      remote.readable
        .pipeTo(new WritableStream({
          write(data) {
            if (closed) return;
            try { ws.send(data); } catch { shutdown(); }
          },
        }))
        .catch(shutdown);
      if (parsed.payload.length) await remoteWriter.write(parsed.payload);
    } catch {
      shutdown();
    }
  }

  ws.addEventListener('message', async (ev) => {
    const chunk = await f(ev.data);
    if (chunk) await feed(chunk);
  });
  ws.addEventListener('close', shutdown);
  ws.addEventListener('error', shutdown);

  if (early) {
    try {
      const b64 = early.split(',')[0].trim().replace(/-/g, '+').replace(/_/g, '/');
      const bin = atob(b64 + '='.repeat((4 - b64.length % 4) % 4));
      const arr = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
      feed(arr);
    } catch {}
  }
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const upgrade = (request.headers.get('Upgrade') || '').toLowerCase();
    if (upgrade !== 'websocket' || url.pathname !== b) {
      return new Response('Not Found', { status: 404 });
    }
    const pair = new WebSocketPair();
    const client = pair[0];
    const server = pair[1];
    server.accept();
    server.binaryType = 'arraybuffer';
    h(server, request.headers.get('sec-websocket-protocol') || '');
    return new Response(null, { status: 101, webSocket: client });
  },
};
