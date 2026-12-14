'use strict';
// Ollama-style on-demand front for Strata (Qwen4-35B-A3B Pi-Agent v4.2 Q4K-Mixed + DFlash2 + P-cores).
// - Listens on 127.0.0.1:11439 (what Pi uses). Idle footprint: one small node process (0 VRAM, 0 pinned RAM).
// - First authorized request starts Strata (`strata.py serve`) on 127.0.0.1:11449, waits until loaded, then forwards.
// - After IDLE minutes with no requests in flight, the entire Strata process tree is killed and all RAM/VRAM is freed.
// Control endpoints (need the API key): GET /ondemand/status, POST /ondemand/unload, POST /ondemand/load
// Env overrides: LLAMA_IDLE_MIN (default 10), LLAMA_ONDEMAND_PORT (default 11439)
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn, spawnSync } = require('child_process');

const ROOT = process.env.STRATA_ONDEMAND_ROOT || __dirname;
const STRATA_DIR = process.env.STRATA_DIR || path.join(process.env.LOCALAPPDATA || '', 'Strata', 'terminal', 'current');
const PROFILE_PATH = process.env.STRATA_PROFILE || path.join(ROOT, 'profile-ondemand.json');
const MEM_GUARD_SCRIPT = process.env.MEM_GUARD_SCRIPT || '';
const PRE_LAUNCH_MIN_FREE_GB = 22.8;
const MIN_HEADROOM_GIB = 4.5;
const MAX_PINNED_EXPERTS_GIB = 15.5;
const RUNTIME_GUARD_MIN_FREE_GB = 3.0;
const RUNTIME_GUARD_TARGET_FREE_GB = 4.5;
const RUNTIME_GUARD_INTERVAL_MS = 30 * 1000;
const RUNTIME_GUARD_COOLDOWN_MS = 120 * 1000;

const CFG = {
  host: '127.0.0.1',
  port: Number(process.env.LLAMA_ONDEMAND_PORT || 11439),
  backendPort: 11449,
  apiKey: process.env.ONDEMAND_API_KEY || 'changeme-local-key',
  alias: 'qwen4-35b-a3b',
  idleMs: Number(process.env.LLAMA_IDLE_MIN || 10) * 60 * 1000,
  startTimeoutMs: 240 * 1000,
  pythonExe: path.join(STRATA_DIR, 'python', 'python.exe'),
  strataPy: path.join(STRATA_DIR, 'strata.py'),
  profile: PROFILE_PATH,
  reasoningEffort: 'high',
  logOut: path.join(ROOT, 'strata-server.out.log'),
  logErr: path.join(ROOT, 'strata-server.err.log'),
  proxyLog: path.join(ROOT, 'ondemand', 'ondemand.log'),
};

const ARGS = [
  CFG.strataPy,
  'serve',
  '--profile', CFG.profile,
  '--host', '127.0.0.1',
  '--port', String(CFG.backendPort),
  '--parallel', '1',
  '--quiet',
];

function computeHeadroomGiB() {
  const freeGiB = require('os').freemem() / 2 ** 30;
  // Strata uses ~2.8 GiB before FileExpertSource + 0.25 GiB margin; cap pinned complement <= MAX_PINNED_EXPERTS_GIB (15.5 GiB for v4/v4.2 Q4K full-resident, 0 disk reads)
  const capHeadroom = freeGiB - 2.8 - 0.25 - MAX_PINNED_EXPERTS_GIB;
  return Math.max(MIN_HEADROOM_GIB, Math.round(capHeadroom * 10) / 10);
}

function strataEnv(headroomGiB) {
  const env = { ...process.env };
  delete env.PYTHONHOME;
  delete env.PYTHONPATH;
  env.PYTHONUTF8 = '1';
  env.PYTHONNOUSERSITE = '1';
  env.STRATA_RESIDENT_HEADROOM_GIB = String(headroomGiB);
  return env;
}

// Official Qwen4-35B-A3B sampling defaults. Only fills fields the client did not set.
const SAMPLING = {
  thinking: { temperature: 1.0, top_p: 0.95, top_k: 20, presence_penalty: 0.0 },
  instruct: { temperature: 0.7, top_p: 0.80, top_k: 20, presence_penalty: 1.5 },
};

function applySampling(bodyBuf) {
  try {
    const j = JSON.parse(bodyBuf.toString('utf8'));
    const kw = j.chat_template_kwargs || {};
    const thinking = !(kw.enable_thinking === false || kw.reasoning_effort === 'off' || j.reasoning_effort === 'none');
    const sent = ['temperature', 'top_p', 'top_k', 'presence_penalty'].filter((k) => j[k] !== undefined);
    const preset = SAMPLING[thinking ? 'thinking' : 'instruct'];
    for (const [k, v] of Object.entries(preset)) if (j[k] === undefined) j[k] = v;
    if (thinking && CFG.reasoningEffort && kw.reasoning_effort === undefined && j.reasoning_effort === undefined) {
      j.chat_template_kwargs = { ...kw, reasoning_effort: CFG.reasoningEffort };
    }
    log(`chat: mode=${thinking ? 'thinking' : 'instruct'} effort=${(j.chat_template_kwargs || {}).reasoning_effort ?? j.reasoning_effort ?? '-'} max_tokens=${j.max_tokens ?? j.max_completion_tokens} client_set=[${sent.join(',')}]`);
    return Buffer.from(JSON.stringify(j));
  } catch { return bodyBuf; }
}

let child = null;          // running strata.py serve wrapper (parent of strata.exe)
let ready = false;         // backend healthy & model loaded
let startPromise = null;   // in-progress load shared by concurrent requests
let inflight = 0;          // requests currently using (or waiting for) the backend
let lastActivity = Date.now();
let loadedAt = null;

function log(msg) {
  const line = `${new Date().toISOString()} ${msg}\n`;
  try { fs.appendFileSync(CFG.proxyLog, line); } catch { /* ignore */ }
}

function json(res, code, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8', 'Content-Length': Buffer.byteLength(body) });
  res.end(body);
}

function killTree(pid) {
  if (!pid) return;
  spawnSync('taskkill.exe', ['/PID', String(pid), '/T', '/F'], { windowsHide: true });
}

function killOrphans() {
  // Clean up any stale strata/llama backend left behind on the internal port or using our profile.
  const profileBaseRe = path.basename(PROFILE_PATH).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  spawnSync('powershell.exe', ['-NoProfile', '-Command',
    `$pids = @(); ` +
    `$pids += (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '${profileBaseRe}' -or ($_.Name -eq 'llama-server.exe' -and $_.CommandLine -match '--port ${CFG.backendPort}\\b') } | Select-Object -ExpandProperty ProcessId); ` +
    `$pids += (Get-NetTCPConnection -LocalPort ${CFG.backendPort} -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess); ` +
    `foreach ($p in ($pids | Select-Object -Unique)) { if ($p -and $p -gt 4) { & taskkill.exe /PID $p /T /F 2>$null | Out-Null } }`],
    { windowsHide: true });
}

function probeHealth() {
  return new Promise((resolve) => {
    const r = http.get({ host: '127.0.0.1', port: CFG.backendPort, path: '/health', timeout: 2500 }, (res) => {
      let d = ''; res.on('data', (c) => { d += c; });
      res.on('end', () => {
        if (res.statusCode !== 200) return resolve(false);
        try {
          const j = JSON.parse(d);
          resolve(j.status === 'ok' && j.loaded === true);
        } catch { resolve(false); }
      });
    });
    r.on('error', () => resolve(false));
    r.on('timeout', () => { r.destroy(); resolve(false); });
  });
}

function preLaunchBoost() {
  return new Promise((resolve) => {
    const freeBefore = require('os').freemem() / 2 ** 30;
    if (freeBefore >= PRE_LAUNCH_MIN_FREE_GB || !fs.existsSync(MEM_GUARD_SCRIPT)) {
      return resolve();
    }
    log(`pre-launch memory boost: free ${freeBefore.toFixed(2)} GB < ${PRE_LAUNCH_MIN_FREE_GB} GB`);
    const p = spawn('powershell.exe', [
      '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', MEM_GUARD_SCRIPT, '-BoostOnce',
    ], { windowsHide: true, stdio: 'ignore' });
    let done = false;
    const finish = (why) => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      const freeAfter = require('os').freemem() / 2 ** 30;
      log(`pre-launch memory boost ${why}: free ${freeBefore.toFixed(2)} -> ${freeAfter.toFixed(2)} GB`);
      resolve();
    };
    const timer = setTimeout(() => { try { p.kill(); } catch {} finish('timeout'); }, 12000);
    p.on('exit', (code) => finish(`done (code ${code})`));
    p.on('error', (e) => finish(`error (${e.message})`));
  });
}

let runtimeGuardTimer = null;
let runtimeGuardRunning = false;
let lastRuntimeGuardAt = 0;

function stopRuntimeMemoryGuard() {
  if (runtimeGuardTimer) {
    clearInterval(runtimeGuardTimer);
    runtimeGuardTimer = null;
    log('runtime memory guard stopped (backend unloaded)');
  }
}

function startRuntimeMemoryGuard() {
  if (runtimeGuardTimer || !MEM_GUARD_SCRIPT || !fs.existsSync(MEM_GUARD_SCRIPT)) return;
  log(`runtime memory guard started (trigger < ${RUNTIME_GUARD_MIN_FREE_GB} GB, target ${RUNTIME_GUARD_TARGET_FREE_GB} GB, every ${RUNTIME_GUARD_INTERVAL_MS / 1000}s)`);
  runtimeGuardTimer = setInterval(() => {
    if (!child || !ready) { stopRuntimeMemoryGuard(); return; }
    if (runtimeGuardRunning) return;
    const now = Date.now();
    if (now - lastRuntimeGuardAt < RUNTIME_GUARD_COOLDOWN_MS) return;
    const freeBefore = require('os').freemem() / 2 ** 30;
    if (freeBefore >= RUNTIME_GUARD_MIN_FREE_GB) return;
    runtimeGuardRunning = true;
    lastRuntimeGuardAt = now;
    log(`runtime memory guard trigger: free ${freeBefore.toFixed(2)} GB < ${RUNTIME_GUARD_MIN_FREE_GB} GB`);
    const p = spawn('powershell.exe', [
      '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', MEM_GUARD_SCRIPT,
      '-RuntimeGuardOnce', '-TargetFreeGB', String(RUNTIME_GUARD_TARGET_FREE_GB), '-ReserveFreeGB', String(RUNTIME_GUARD_TARGET_FREE_GB),
    ], { windowsHide: true, stdio: 'ignore' });
    let done = false;
    const finish = (why) => {
      if (done) return;
      done = true;
      clearTimeout(t);
      runtimeGuardRunning = false;
      const freeAfter = require('os').freemem() / 2 ** 30;
      log(`runtime memory guard ${why}: free ${freeBefore.toFixed(2)} -> ${freeAfter.toFixed(2)} GB`);
    };
    const t = setTimeout(() => { try { p.kill(); } catch {} finish('timeout'); }, 12000);
    p.on('exit', (code) => finish(`done (code ${code})`));
    p.on('error', (e) => finish(`error (${e.message})`));
  }, RUNTIME_GUARD_INTERVAL_MS);
  if (runtimeGuardTimer.unref) runtimeGuardTimer.unref();
}

function ensureBackend() {
  if (child && ready) return Promise.resolve();
  if (startPromise) return startPromise;
  startPromise = preLaunchBoost().then(() => new Promise((resolve, reject) => {
    const t0 = Date.now();
    const headroomGiB = computeHeadroomGiB();
    log(`loading strata Q4K-Mixed (free RAM ${(require('os').freemem() / 2 ** 30).toFixed(1)} GB, headroom=${headroomGiB} GiB, maxPinned=${MAX_PINNED_EXPERTS_GIB} GiB)`);
    const fo = fs.openSync(CFG.logOut, 'w');
    const fe = fs.openSync(CFG.logErr, 'w');
    const c = spawn(CFG.pythonExe, ARGS, {
      cwd: STRATA_DIR,
      env: strataEnv(headroomGiB),
      stdio: ['ignore', fo, fe],
      windowsHide: true,
    });
    fs.closeSync(fo); fs.closeSync(fe);
    child = c; ready = false;
    let settled = false;
    const fail = (why) => { if (settled) return; settled = true; log(`load failed: ${why}`); reject(new Error(why)); };
    c.on('error', (e) => fail(`spawn error ${e.message}`));
    c.on('exit', (code) => {
      log(`strata backend exited (code ${code})`);
      if (child === c) { child = null; ready = false; loadedAt = null; stopRuntimeMemoryGuard(); }
      fail(`strata exited during load (code ${code}); see ${CFG.logErr}`);
    });
    const tick = async () => {
      if (settled) return;
      if (await probeHealth()) {
        log(`strata loaded in ${((Date.now() - t0) / 1000).toFixed(1)} s (pid ${c.pid})`);
        if (child !== c) return fail('backend exited during ready check');
        settled = true; ready = true; loadedAt = Date.now(); lastActivity = Date.now();
        startRuntimeMemoryGuard();
        return resolve();
      }
      if (Date.now() - t0 > CFG.startTimeoutMs) {
        killTree(c.pid);
        return fail('load timeout');
      }
      setTimeout(tick, 1000);
    };
    setTimeout(tick, 1500);
  })).finally(() => { startPromise = null; });
  return startPromise;
}

// ---- Rescue "thinking only" replies ------------------------------------------------------
const RESCUE_NOTE = '\n\n[proxy] 上一次生成在思考中途结束（无回复、无工具调用），已自动重新生成：\n\n';
function canRegenerate(bodyBuf) {
  try { return JSON.parse(bodyBuf.toString('utf8')).temperature !== 0; } catch { return false; }
}
function isThinkingOnly(finish, reasoning, hadContent, hadTools) {
  return finish === 'stop' && !!reasoning && !hadContent && !hadTools;
}

function backendRequest(bodyBuf, headers, onResponse, onError) {
  const h = { ...headers, 'content-length': String(bodyBuf.length) };
  const r = http.request({ host: '127.0.0.1', port: CFG.backendPort, method: 'POST', path: '/v1/chat/completions', headers: h }, onResponse);
  r.on('error', onError);
  r.end(bodyBuf);
  return r;
}

function relayChat(ur, res, bodyBuf, headers) {
  let isStream = false;
  try { isStream = JSON.parse(bodyBuf.toString('utf8')).stream === true; } catch { /* ignore */ }
  if (!isStream) {
    const chunks = [];
    ur.on('data', (c) => chunks.push(c));
    ur.on('end', () => {
      const raw = Buffer.concat(chunks);
      let j; try { j = JSON.parse(raw.toString('utf8')); } catch { return res.end(raw); }
      const ch = j.choices && j.choices[0]; const m = ch && ch.message;
      if (!(m && isThinkingOnly(ch.finish_reason, m.reasoning_content, !!m.content, !!(m.tool_calls && m.tool_calls.length)))
        || !canRegenerate(bodyBuf)) return res.end(raw);
      log(`rescue: reply ended inside thinking (${m.reasoning_content.length} chars), regenerating (non-stream)`);
      backendRequest(bodyBuf, headers, (r2) => {
        const c2 = []; r2.on('data', (c) => c2.push(c));
        r2.on('end', () => {
          try {
            const k = JSON.parse(Buffer.concat(c2).toString('utf8')); const ch2 = k.choices[0]; const m2 = ch2.message;
            const ok = !isThinkingOnly(ch2.finish_reason, m2.reasoning_content, !!m2.content, !!(m2.tool_calls && m2.tool_calls.length));
            log(`rescue: retry ${ok ? 'produced' : 'again had no'} answer (content ${(m2.content || '').length} chars, tool_calls ${(m2.tool_calls || []).length})`);
            if (ok) return res.end(Buffer.concat(c2));
          } catch (e) { log(`rescue failed: ${e.message}`); }
          res.end(raw);
        });
      }, (e) => { log(`rescue failed: ${e.message}`); res.end(raw); });
    });
    return;
  }

  let buf = '', reasoning = '', hadContent = false, hadTools = false, finish = null, meta = null;
  const held = [];
  const scan = (evt) => {
    const line = evt.split('\n').find((l) => l.startsWith('data: '));
    if (!line) return { pass: true };
    const data = line.slice(6).trim();
    if (data === '[DONE]') return { hold: true };
    let o; try { o = JSON.parse(data); } catch { return { pass: true }; }
    if (!meta && o.id) meta = { id: o.id, created: o.created, model: o.model };
    const c = o.choices && o.choices[0];
    if (c && c.delta) {
      if (c.delta.reasoning_content) reasoning += c.delta.reasoning_content;
      if (c.delta.content) hadContent = true;
      if (c.delta.tool_calls) hadTools = true;
    }
    if ((c && c.finish_reason) || finish) { if (c && c.finish_reason) finish = c.finish_reason; return { hold: true }; }
    return { pass: true };
  };
  const flushHeld = () => { for (const e of held) res.write(e); held.length = 0; };
  ur.setEncoding('utf8');
  ur.on('data', (d) => {
    buf += d;
    let i;
    while ((i = buf.indexOf('\n\n')) >= 0) {
      const evt = buf.slice(0, i + 2); buf = buf.slice(i + 2);
      if (scan(evt).hold) held.push(evt); else res.write(evt);
    }
  });
  ur.on('end', () => {
    if (buf) held.push(buf);
    if (!isThinkingOnly(finish, reasoning, hadContent, hadTools) || !canRegenerate(bodyBuf) || res.destroyed) { flushHeld(); return res.end(); }
    log(`rescue: reply ended inside thinking (${reasoning.length} chars), regenerating (stream)`);
    const m0 = meta || { id: 'chatcmpl-rescue', created: Math.floor(Date.now() / 1000), model: CFG.alias };
    res.write(`data: ${JSON.stringify({ ...m0, object: 'chat.completion.chunk', choices: [{ index: 0, delta: { reasoning_content: RESCUE_NOTE }, finish_reason: null }] })}\n\n`);
    const r2 = backendRequest(bodyBuf, headers, (s2) => {
      s2.setEncoding('utf8');
      let b2 = '', content2 = 0, tools2 = false, finish2 = null;
      const peek = (evt) => {
        const line = evt.split('\n').find((l) => l.startsWith('data: '));
        if (!line || line.includes('[DONE]')) return;
        try {
          const c = JSON.parse(line.slice(6)).choices?.[0];
          if (c?.delta?.content) content2 += c.delta.content.length;
          if (c?.delta?.tool_calls) tools2 = true;
          if (c?.finish_reason) finish2 = c.finish_reason;
        } catch { /* ignore */ }
      };
      s2.on('data', (d) => {
        b2 += d;
        let i;
        while ((i = b2.indexOf('\n\n')) >= 0) { const evt = b2.slice(0, i + 2); b2 = b2.slice(i + 2); peek(evt); if (!res.destroyed) res.write(evt); }
      });
      s2.on('end', () => {
        if (b2 && !res.destroyed) res.write(b2);
        log(`rescue: retry finished (${finish2}), content ${content2} chars, tool_calls ${tools2}`);
        res.end();
      });
    }, (e) => { log(`rescue failed: ${e.message}`); flushHeld(); res.end(); });
    res.on('close', () => { if (!res.writableFinished) r2.destroy(); });
  });
}

// ---- GPU clock floor while generating ----------------------------------------------------
const GPU_MIN_MHZ = 2400, GPU_MAX_MHZ = 3105, GPU_RELEASE_MS = 15000;
let gpuLocked = false, gpuReleaseTimer = null, gpuWarned = false;
function nvsmi(args) {
  const c = spawn('nvidia-smi', args, { windowsHide: true });
  let out = ''; c.stdout.on('data', (d) => { out += d; }); c.stderr.on('data', (d) => { out += d; });
  c.on('close', (code) => {
    if (code !== 0 && !gpuWarned) { gpuWarned = true; log(`gpu clock control unavailable (needs admin): ${out.trim().slice(0, 160)}`); }
  });
  c.on('error', () => {});
}
function gpuBoost(on) {
  if (on) {
    if (gpuReleaseTimer) { clearTimeout(gpuReleaseTimer); gpuReleaseTimer = null; }
    if (!gpuLocked) { gpuLocked = true; nvsmi(['-lgc', `${GPU_MIN_MHZ},${GPU_MAX_MHZ}`]); }
  } else if (gpuLocked && !gpuReleaseTimer) {
    gpuReleaseTimer = setTimeout(() => { gpuReleaseTimer = null; if (inflight === 0) { gpuLocked = false; nvsmi(['-rgc']); } }, GPU_RELEASE_MS);
  }
}

function stopBackend(reason) {
  if (!child) return false;
  const pid = child.pid;
  log(`unloading strata (${reason}, pid ${pid})`);
  child = null; ready = false; loadedAt = null;
  stopRuntimeMemoryGuard();
  killTree(pid);
  return true;
}

function status() {
  return {
    proxy: 'ok',
    engine: 'strata-0.1.77-dflash2-pcores',
    backend: ready ? 'loaded' : (startPromise ? 'loading' : 'unloaded'),
    pid: child ? child.pid : null,
    inflight,
    idle_seconds: Math.round((Date.now() - lastActivity) / 1000),
    unload_after_minutes: CFG.idleMs / 60000,
    loaded_seconds: loadedAt ? Math.round((Date.now() - loadedAt) / 1000) : null,
  };
}

const server = http.createServer(async (req, res) => {
  const url = req.url.split('?')[0];
  if (url === '/health') return json(res, 200, { status: 'ok', ...status() });

  if (req.headers.authorization !== `Bearer ${CFG.apiKey}`) {
    return json(res, 401, { error: { code: 401, message: 'Invalid API Key', type: 'authentication_error' } });
  }
  if (url === '/ondemand/status') return json(res, 200, status());
  if (url === '/ondemand/unload') return json(res, 200, { unloaded: stopBackend('manual') });
  // Model listing must not trigger a load (Pi may query it at startup).
  if (url === '/v1/models' || url === '/models') {
    return json(res, 200, { object: 'list', data: [{ id: CFG.alias, object: 'model', owned_by: 'strata', created: 0 }] });
  }

  inflight++;
  gpuBoost(true);
  let done = false;
  const finish = () => { if (done) return; done = true; inflight--; lastActivity = Date.now(); if (inflight === 0) gpuBoost(false); };
  res.on('close', finish);

  const chunks = [];
  try { for await (const c of req) chunks.push(c); } catch { finish(); return; }
  let body = Buffer.concat(chunks);
  if (url.endsWith('/chat/completions')) body = applySampling(body);

  if (!ready) {
    let summary = '';
    try { const j = JSON.parse(body.toString('utf8')); summary = ` max_tokens=${j.max_tokens ?? j.max_completion_tokens} msgs=${(j.messages || []).length} last_role=${(j.messages || []).slice(-1)[0]?.role}`; } catch { /* ignore */ }
    log(`load triggered by ${req.method} ${url} ua="${req.headers['user-agent'] || ''}"${summary}`);
  }
  try { await ensureBackend(); } catch (e) {
    finish();
    return json(res, 503, { error: { code: 503, message: `model failed to load: ${e.message}`, type: 'unavailable_error' } });
  }
  if (url === '/ondemand/load') { finish(); return json(res, 200, status()); }

  const headers = { ...req.headers, host: `127.0.0.1:${CFG.backendPort}` };
  delete headers['transfer-encoding'];
  delete headers['authorization'];
  if (body.length || req.method === 'POST') headers['content-length'] = String(body.length);
  const up = http.request({
    host: '127.0.0.1', port: CFG.backendPort, method: req.method, path: req.url, headers,
  }, (ur) => {
    res.writeHead(ur.statusCode, ur.headers);
    if (url.endsWith('/chat/completions') && ur.statusCode === 200) return relayChat(ur, res, body, headers);
    ur.pipe(res);
  });
  up.on('error', (e) => {
    log(`upstream error: ${e.message}`);
    if (!res.headersSent) json(res, 502, { error: { code: 502, message: `backend error: ${e.message}`, type: 'server_error' } });
    else res.destroy();
  });
  res.on('close', () => { if (!res.writableFinished) up.destroy(); });
  up.end(body);
});
server.requestTimeout = 0;
server.headersTimeout = 60 * 1000;

setInterval(() => {
  if (child && ready && inflight === 0 && Date.now() - lastActivity > CFG.idleMs) {
    stopBackend(`idle ${Math.round((Date.now() - lastActivity) / 60000)} min`);
  }
}, 15 * 1000);

for (const sig of ['SIGINT', 'SIGTERM', 'SIGBREAK']) {
  process.on(sig, () => { stopBackend(sig); spawnSync('nvidia-smi', ['-rgc'], { windowsHide: true }); process.exit(0); });
}
process.on('exit', () => { if (child) killTree(child.pid); });

server.on('error', (e) => { log(`listen error: ${e.message}`); process.exit(1); });
killOrphans();
server.listen(CFG.port, CFG.host, () => log(`strata on-demand proxy listening on http://${CFG.host}:${CFG.port} (idle unload ${CFG.idleMs / 60000} min)`));
