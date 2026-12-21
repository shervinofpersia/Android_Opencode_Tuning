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
  if (buf.length < off + 1) return null;

  const cmd = buf[off++];
  if (cmd === 3) return { cmd: 3, port: 0, address: '', payload: buf.subarray(off) };
  if (buf.length < off + 4) return null;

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

  if (cmd !== 1 && cmd !== 3) return { error: true };

  return { cmd, port, address, payload: buf.subarray(off) };
}

function h(ws, early) {
  let acc = new Uint8Array(0);
  let remote = null;
  let remoteWriter = null;
  let m = null;
  let closed = false;

  const shutdown = () => {
    if (closed) return;
    closed = true;
    try { remoteWriter?.releaseLock?.(); } catch {}
    try { remote?.close?.(); } catch {}
    if (m) {
      for (const s of m.s.values()) {
        s.closed = true;
        try { s.w?.releaseLock?.(); } catch {}
        try { s.r?.close?.(); } catch {}
      }
      m.s.clear();
    }
    try { ws.close(); } catch {}
  };

  function q(id, st, op, data) {
    if (closed) return;
    const has = !!(data && data.length);
    const out = new Uint8Array(has ? 8 + data.length : 6);
    out[0] = 0;
    out[1] = 4;
    out[2] = (id >> 8) & 255;
    out[3] = id & 255;
    out[4] = st;
    out[5] = has ? 1 : op;
    if (has) {
      out[6] = (data.length >> 8) & 255;
      out[7] = data.length & 255;
      out.set(data, 8);
    }
    try { ws.send(out); } catch { shutdown(); }
  }

  function t(id, data) {
    for (let i = 0; i < data.length; i += 8192) {
      q(id, 2, 1, data.subarray(i, Math.min(i + 8192, data.length)));
    }
  }

  function w(id, failed, notify) {
    const s = m && m.s.get(id);
    if (s) {
      if (s.closed) return;
      s.closed = true;
      m.s.delete(id);
      try { s.w?.releaseLock?.(); } catch {}
      try { s.r?.close?.(); } catch {}
    }
    if (notify !== false) q(id, 3, failed ? 2 : 0, null);
  }

  function v(s, data) {
    if (!s || s.closed) return;
    s.q = s.q.then(async () => {
      if (s.closed) return;
      try { await s.w.write(data); }
      catch { w(s.id, true, true); }
    }).catch(() => {});
  }

  function u(id, host, port) {
    const s = { id, r: null, w: null, closed: false, q: Promise.resolve() };
    m.s.set(id, s);
    try {
      s.r = connect({ hostname: host, port });
      s.w = s.r.writable.getWriter();
    } catch {
      m.s.delete(id);
      q(id, 3, 2, null);
      return;
    }
    (async () => {
      try {
        const rd = s.r.readable.getReader();
        while (!closed && !s.closed) {
          const x = await rd.read();
          if (x.done) break;
          if (s.closed) break;
          if (x.value && x.value.length) t(id, x.value instanceof Uint8Array ? x.value : new Uint8Array(x.value));
        }
      } catch {}
      if (!s.closed) {
        s.closed = true;
        m.s.delete(id);
        try { s.w?.releaseLock?.(); } catch {}
        try { s.r?.close?.(); } catch {}
        q(id, 3, 0, null);
      }
    })();
  }

  function r(chunk) {
    if (closed || !chunk || !chunk.length) return;
    m.b = e(m.b, chunk);
    while (!closed) {
      const z = m.b;
      if (z.length < 2) return;
      const ml = (z[0] << 8) | z[1];
      if (ml < 4) { shutdown(); return; }
      if (z.length < 2 + ml) return;
      const md = z.subarray(2, 2 + ml);
      const id = (md[0] << 8) | md[1];
      const st = md[2];
      const op = md[3];
      let net = 0;
      let host = '';
      let port = 0;
      if (st === 1) {
        if (ml < 8) { shutdown(); return; }
        net = md[4];
        port = (md[5] << 8) | md[6];
        let i = 7;
        const at = md[i++];
        if (at === 1) {
          if (i + 4 > ml) { shutdown(); return; }
          host = `${md[i]}.${md[i + 1]}.${md[i + 2]}.${md[i + 3]}`;
          i += 4;
        } else if (at === 2) {
          if (i + 1 > ml) { shutdown(); return; }
          const l = md[i++];
          if (i + l > ml) { shutdown(); return; }
          host = new TextDecoder().decode(md.subarray(i, i + l));
          i += l;
        } else if (at === 3) {
          if (i + 16 > ml) { shutdown(); return; }
          const p = [];
          for (let j = 0; j < 8; j++) p.push(((md[i + j * 2] << 8) | md[i + j * 2 + 1]).toString(16));
          host = p.join(':');
          i += 16;
        } else {
          shutdown();
          return;
        }
      } else if (st !== 2 && st !== 3 && st !== 4) {
        shutdown();
        return;
      }
      let tot = 2 + ml;
      let pl = null;
      if (op & 1) {
        if (z.length < tot + 2) return;
        const n = (z[tot] << 8) | z[tot + 1];
        if (z.length < tot + 2 + n) return;
        pl = z.slice(tot + 2, tot + 2 + n);
        tot += 2 + n;
      }
      m.b = z.subarray(tot);
      if (st === 1) {
        if (net === 1) {
          const old = m.s.get(id);
          if (old) w(id, false, false);
          u(id, host, port);
          if (pl && pl.length) v(m.s.get(id), pl);
        } else {
          q(id, 3, 2, null);
        }
      } else if (st === 2) {
        const s = m.s.get(id);
        if (s && pl && pl.length) v(s, pl);
      } else if (st === 3) {
        w(id, false, false);
      }
    }
  }

  async function feed(chunk) {
    if (closed || !chunk || !chunk.length) return;
    if (m) { r(chunk); return; }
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
      ws.send(new Uint8Array([0, 0]));
    } catch {
      shutdown();
      return;
    }
    if (parsed.cmd === 3) {
      m = { b: new Uint8Array(0), s: new Map() };
      if (parsed.payload.length) r(parsed.payload);
      return;
    }
    try {
      remote = connect({ hostname: parsed.address, port: parsed.port });
      remoteWriter = remote.writable.getWriter();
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
