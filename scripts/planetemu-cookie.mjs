// Ouvre planetemu.net dans Chrome (CDP) et imprime les cookies du domaine,
// pour récupérer le cookie cf_clearance du challenge Cloudflare.
//
// Usage : node planetemu-cookie.mjs [url]
//
// Note : le cookie obtenu appartient au navigateur qui l'a produit ; curl ne
// le réutilise pas (liée à l'empreinte TLS du client). Pour télécharger les
// ROMs, voir cdp-download.mjs.
const url = process.argv[2] || "https://www.planetemu.net/rom/sega-mega-drive/golden-axe-world";
import { execFile } from "node:child_process";

const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const port = 9222 + Math.floor(Math.random() * 500);
const profile = `/tmp/chrome-pe-${port}`;

const child = execFile(CHROME, [
  `--remote-debugging-port=${port}`,
  `--user-data-dir=${profile}`, "--no-first-run",
  "--no-default-browser-check", "--disable-blink-features=AutomationControlled", "--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36", "about:blank",
], (err) => { if (err) console.error("chrome:", err.message); });

// attend que le endpoint CDP réponde
let list;
for (let i = 0; i < 50; i++) {
  await new Promise((r) => setTimeout(r, 500));
  try {
    const res = await fetch(`http://127.0.0.1:${port}/json/list`);
    list = await res.json();
    if (list.length) break;
  } catch { /* pas encore prêt */ }
}
const target = list.find((t) => t.type === "page");
const ws = new WebSocket(target.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
};
const send = (method, params = {}) => new Promise((res) => {
  const mid = ++id; pending.set(mid, res);
  ws.send(JSON.stringify({ id: mid, method, params }));
});
await new Promise((r) => { ws.onopen = r; });
await send("Page.enable");
await send("Page.navigate", { url });
// laisse le temps au challenge JS de se résoudre
for (let i = 0; i < 300; i++) {
  await new Promise((r) => setTimeout(r, 1000));
  const r = await send("Runtime.evaluate", { expression: "document.title + '|' + !!document.querySelector('form.downloadForm')", returnByValue: true });
  const val = r.result?.result?.value ?? "";
  if (val.endsWith("|true")) { console.error("challenge résolu:", val); break; }
  if (i === 299) console.error("timeout:", val);
}
const cookies = await send("Network.getCookies", { urls: [url] });
for (const c of cookies.result?.cookies ?? []) console.log(`${c.name}=${c.value}`);
ws.close();
child.kill();
process.exit(0);