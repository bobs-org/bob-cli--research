#!/usr/bin/env node
// Scratch-vault Track Card probe (research only). Launches an owned Obsidian
// against a copied fixture vault under xvfb, opens track/record/album notes in
// Live Preview and Reading view, records DOM probes, and screenshots them.
// Never touches the live vault: BOB_DIR, HOME, and the profile are scratch.
"use strict";
const { spawn, spawnSync } = require("node:child_process");
const crypto = require("node:crypto");
const fs = require("node:fs");
const net = require("node:net");
const path = require("node:path");

const [vaultDir, outDir, executable, bobBin] = process.argv.slice(2);
if (!vaultDir || !outDir || !executable || !bobBin) {
  console.error("usage: probe.cjs VAULT OUT OBSIDIAN BOB");
  process.exit(2);
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const scratch = path.dirname(path.resolve(vaultDir));
const vault = fs.realpathSync(vaultDir);
fs.mkdirSync(outDir, { recursive: true });
const home = path.join(scratch, "home");
const profile = path.join(scratch, "profile");
const xdg = path.join(scratch, "xdg");
for (const d of [home, profile, xdg]) fs.mkdirSync(d, { recursive: true });
fs.writeFileSync(path.join(profile, "obsidian.json"), JSON.stringify({ vaults: { [crypto.randomBytes(8).toString("hex")]: { path: vault, ts: Date.now(), open: true } } }));

const bobEnv = { ...process.env, BOB_DIR: vault, HOME: home, XDG_CONFIG_HOME: xdg, NO_COLOR: "1", BOB_CONFIG_FILE: "/definitely/missing/bob-config.yml" };
const git = (args) => spawnSync("git", args, { cwd: vault, encoding: "utf8" });
if (!fs.existsSync(path.join(vault, ".git"))) {
  git(["init", "-q"]); git(["config", "user.email", "probe@example.com"]); git(["config", "user.name", "Probe"]);
  git(["add", "."]); git(["commit", "-q", "-m", "fixture"]);
  const origin = vault + ".origin.git";
  spawnSync("git", ["init", "-q", "--bare", origin]);
  git(["remote", "add", "origin", origin]); git(["push", "-q", "-u", "origin", "HEAD"]);
}
if (process.env.PLUGINS_MIN) {
  const cp = path.join(vault, ".obsidian", "community-plugins.json");
  const keep = JSON.parse(fs.readFileSync(cp, "utf8")).filter((id) => id.startsWith("bob-") || id === "obsidian-relative-line-numbers" || id === "task-status-cycler" || id === "block-id-prompt");
  fs.writeFileSync(cp, JSON.stringify(keep));
}
const synced = spawnSync(bobBin, ["albums", "sync", "-f", "json"], { env: bobEnv, encoding: "utf8", maxBuffer: 64 << 20 });
const report = { syncStatus: synced.status, syncErr: String(synced.stderr || "").slice(0, 400), syncOut: String(synced.stdout || "").slice(0, 600), probes: {} };

class Cdp {
  constructor(ws) { this.ws = ws; this.id = 1; this.pending = new Map();
    ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); const p = this.pending.get(m.id); if (!p) return; this.pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result || {}); }); }
  static connect(url) { return new Promise((res, rej) => { const ws = new WebSocket(url); ws.addEventListener("open", () => res(new Cdp(ws)), { once: true }); ws.addEventListener("error", () => rej(new Error("ws error")), { once: true }); }); }
  call(method, params = {}) { const id = this.id++; return new Promise((res, rej) => { this.pending.set(id, { res, rej }); this.ws.send(JSON.stringify({ id, method, params })); setTimeout(() => { if (this.pending.has(id)) { this.pending.delete(id); rej(new Error(method + " timeout")); } }, 30000); }); }
  async eval(expression) { const r = await this.call("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true, userGesture: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result?.value; }
  close() { try { this.ws.close(); } catch {} }
}
const freePort = () => new Promise((res) => { const s = net.createServer(); s.listen(0, "127.0.0.1", () => { const p = s.address().port; s.close(() => res(p)); }); });

const PROBE = `(() => { try {
  const app = window.app; const leaf = app.workspace.activeLeaf; const view = leaf?.view; const st = view?.getState?.() || {};
  const root = view?.containerEl; const surface = root?.querySelector(st.mode === "preview" ? ".markdown-preview-view" : ".markdown-source-view");
  const vis = (el) => { if (!el) return false; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.display !== "none" && cs.visibility !== "hidden"; };
  const plugin = app.plugins.plugins["bob-ledger-tools"]; const path = view?.file?.path || "";
  const cards = Array.from(surface?.querySelectorAll(".bob-property-card") || []).map((c) => ({ cls: c.className, kind: c.getAttribute("data-card-kind"), visible: vis(c), text: (c.innerText || "").slice(0, 400) }));
  const meta = Array.from(surface?.querySelectorAll(".metadata-container") || []).map((m) => ({ visible: vis(m) }));
  const trackCallouts = Array.from(surface?.querySelectorAll('.callout[data-callout="track"]') || []).map((c) => ({ visible: vis(c) }));
  let rs = null; try { const s = plugin?.albumReportState?.(); rs = s ? { hasReport: Boolean(s.report), caps: s.report?.capabilities || null, unavailable: s.unavailable, refreshing: s.refreshing, stale: s.stale, error: String(s.error || "").slice(0, 200) } : null; } catch (e) { rs = { err: String(e) }; }
  let model = null; try { const m = plugin?.trackCardModelFor?.(path); model = m ? { title: m.title, dek: m.dek, state: m.state, kicker: m.kicker, ring: m.ring && { position: m.ring.position, size: m.ring.size } } : null; } catch (e) { model = { err: String(e) }; }
  let props = null; try { const key = plugin?.propertyCapabilityCurrentBobKey?.(); props = { key, state: plugin?.propertyCapabilityState?.(key), ready: plugin?.propertyCapabilityRoutingReady?.() }; } catch (e) { props = { err: String(e) }; }
  return { path, mode: st.mode, source: st.source, trackActive: plugin?.trackCardActive, surfaceClass: surface?.className || "",
    cards, meta, trackCallouts, reportState: rs, model, props,
    inlineTitleVisible: vis(surface?.querySelector(".inline-title")) };
} catch (e) { return { error: String(e && e.stack || e) }; } })()`;

async function open(client, file, mode) {
  const state = mode === "preview" ? { mode: "preview", source: false } : { mode: "source", source: false };
  return client.eval(`(async () => { const f = app.vault.getAbstractFileByPath(${JSON.stringify(file)}); if (!f) return "missing";
    const leaf = app.workspace.getLeaf(false); await leaf.openFile(f, { state: ${JSON.stringify(state)} });
    await leaf.view.setState(Object.assign({}, leaf.view.getState(), ${JSON.stringify(state)}), { history: false });
    try { const ed = leaf.view.editor; if (ed && ${JSON.stringify(mode)} !== "preview") ed.setCursor({ line: Number(${JSON.stringify(process.env.CURSOR_LINE || "40")}), ch: 0 }); } catch {}
    await new Promise((r) => setTimeout(r, 600));
    try { if (${JSON.stringify(mode)} === "preview") leaf.view.previewMode.applyScroll(0); else leaf.view.editor.scrollTo(0, 0); } catch {}
    return "ok"; })()`);
}

(async () => {
  const port = await freePort();
  const child = spawn(executable, ["--no-sandbox", `--user-data-dir=${profile}`, `--remote-debugging-port=${port}`, "--remote-allow-origins=http://127.0.0.1/*", vault],
    { stdio: "ignore", cwd: vault, env: { ...bobEnv, DISPLAY: process.env.DISPLAY || ":99" } });
  let client = null;
  try {
    const deadline = Date.now() + 90000;
    while (!client && Date.now() < deadline) {
      await sleep(700);
      let targets = []; try { targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); } catch { continue; }
      for (const t of targets.filter((t) => t.type === "page" && t.webSocketDebuggerUrl)) {
        const c = await Cdp.connect(t.webSocketDebuggerUrl).catch(() => null); if (!c) continue;
        const bp = await c.eval("window.app?.vault?.adapter?.basePath || null").catch(() => null);
        if (bp && fs.realpathSync(bp) === vault) { client = c; break; } c.close();
      }
    }
    if (!client) throw new Error("no owned target");
    await client.call("Page.enable"); await client.call("Runtime.enable");
    for (let i = 0; i < 30; i++) { const clicked = await client.eval(`(() => { const b = Array.from(document.querySelectorAll("button")).find((x) => /Trust author and enable plugins/i.test(x.textContent || "")); if (b) { b.click(); return true; } return false; })()`).catch(() => false); if (clicked) break; await sleep(300); }
    for (let i = 0; i < 60; i++) { if (await client.eval(`Boolean(app.plugins?.plugins?.["bob-ledger-tools"])`).catch(() => false)) break; await sleep(500); }
    await client.call("Emulation.setDeviceMetricsOverride", { width: 1440, height: 1100, deviceScaleFactor: 1, mobile: false });
    await sleep(8000); // let the album report and props probes settle
    const scenarios = (process.env.SCENARIOS || "track-live:sase_blog_zettel/tracks/section/turn.md:live,track-reading:sase_blog_zettel/tracks/section/turn.md:preview,record-live:sase_blog_zettel/agents_are_single_turn.md:live,album-live:sase_blog_zettel.md:live").split(",");
    for (const s of scenarios) {
      const [name, file, mode] = s.split(":");
      report.probes[name] = { open: await open(client, file, mode).catch((e) => String(e)) };
      await sleep(Number(process.env.SETTLE_MS || 4000));
      report.probes[name].probe = await client.eval(PROBE).catch((e) => ({ error: String(e) }));
      const hook = process.env["HOOK_" + name.replace(/-/g, "_")];
      if (hook) { report.probes[name].hook = await client.eval(fs.readFileSync(hook, "utf8")).catch((e) => ({ error: String(e) })); await sleep(700); }
      const shot = await client.call("Page.captureScreenshot", { format: "png", fromSurface: true });
      fs.writeFileSync(path.join(outDir, `${name}.png`), Buffer.from(shot.data, "base64"));
    }
  } catch (e) {
    report.error = String(e && e.stack || e);
  } finally {
    if (client) client.close();
    child.kill("SIGTERM");
    fs.writeFileSync(path.join(outDir, "report.json"), JSON.stringify(report, null, 2));
    console.log(JSON.stringify(report, null, 2).slice(0, 6000));
    setTimeout(() => process.exit(0), 1500);
  }
})();
