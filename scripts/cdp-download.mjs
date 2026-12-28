// Télécharge les ROMs depuis planetemu.net via Chrome (CDP), pour passer le
// challenge Cloudflare qu'un simple curl ne franchit pas.
//
// Usage : node cdp-download.mjs <selection.tsv> <ids.tsv>
//   Chaque jeu est dézippé dans ~/ROMs/<plateforme>/<jeu>/, sauf les ROM sets
//   Neo Geo qui restent zippés pour FBNeo ; les dossiers déjà peuplés sont
//   ignorés (reprise idempotente).
import { execFile } from "node:child_process";
import { readFileSync, writeFileSync, mkdirSync, readdirSync, rmSync, existsSync, copyFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

const [selectionPath, idsPath] = process.argv.slice(2);
const ROMS = join(homedir(), "ROMs");
const PORT = 9400;
const PROFILE = "/tmp/chrome-pe-dl";
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const BASE = "https://www.planetemu.net";
// Les ROM sets Neo Geo AES/MVS doivent rester zippés pour FBNeo ; les autres
// plateformes conservent le comportement historique (extraction dans le dossier).
const KEEP_ZIP_PLATFORMS = new Set(["neogeo"]);

const ids = new Map();
for (const line of readFileSync(idsPath, "utf8").split("\n")) {
  const [slug, id] = line.split("\t");
  if (slug) ids.set(slug, id);
}
const selection = readFileSync(selectionPath, "utf8")
  .split("\n")
  .filter((l) => l.trim())
  .map((l) => l.split("\t"));

// Un jeu multi-disques occupe plusieurs lignes (un disque par ligne) avec le
// même dossier : ne le considérer « déjà présent » qu'avec tous ses disques.
// Clé = plateforme/dossier (un même titre existe sur plusieurs machines).
const expected = new Map();
for (const [, , platform, game] of selection) {
  const key = `${platform}/${game}`;
  expected.set(key, (expected.get(key) || 0) + 1);
}

const child = execFile(CHROME, [
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${PROFILE}`,
  "--no-first-run", "--no-default-browser-check", "about:blank",
], () => {});

let list;
for (let i = 0; i < 60; i++) {
  await new Promise((r) => setTimeout(r, 500));
  try {
    list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
    if (list.length) break;
  } catch {}
}
const ws = new WebSocket(list.find((t) => t.type === "page").webSocketDebuggerUrl);
let msgId = 0;
const pending = new Map();
ws.onmessage = (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
};
const send = (method, params = {}) => new Promise((res, rej) => {
  const mid = ++msgId; pending.set(mid, res);
  ws.send(JSON.stringify({ id: mid, method, params }));
  setTimeout(() => { if (pending.has(mid)) { pending.delete(mid); rej(new Error("timeout " + method)); } }, 120000);
});
await new Promise((r) => { ws.onopen = r; });

await send("Page.enable");
// navigue vers une fiche de ROM (page dynamique) pour que le navigateur
// franchisse le challenge Cloudflare ; la page machine est en cache et ne
// déclenche pas la vérification.
const first = selection[0];
await send("Page.navigate", { url: `${BASE}/rom/${first[0]}/${first[1]}` });
for (let i = 0; i < 360; i++) {
  await new Promise((r) => setTimeout(r, 1000));
  const r = await send("Runtime.evaluate", {
    expression: "!!document.querySelector('form.downloadForm') ? 'ok' : document.title",
    returnByValue: true,
  });
  const val = r.result?.result?.value ?? "";
  if (val === "ok") break;
  if (i === 359) console.error("challenge toujours là après 6 min:", val);
}

const fetchZip = async (id) => {
  let r;
  try {
    r = await send("Runtime.evaluate", {
    expression: `
      (async () => {
        const q = await (await fetch("/download/quota", { credentials: "same-origin" })).json();
        if (q.blocked) return { error: "blocked:" + (q.retryAfter || 60) };
        const res = await fetch("/download/rom", {
          method: "POST", credentials: "same-origin",
          headers: { "Content-Type": "application/x-www-form-urlencoded" },
          body: "id=${id}&pass=" + encodeURIComponent(q.pass || ""),
          redirect: "follow",
        });
        if (!res.ok) return { error: res.status };
        const m = (res.url || "").match(/token=([a-f0-9]+)/);
        if (!m) return { error: "no-token" };
        const res2 = await fetch("/download/rom?token=" + m[1], { credentials: "same-origin" });
        if (!res2.ok) return { error: res2.status };
        const buf = await res2.arrayBuffer();
        const bytes = new Uint8Array(buf);
        let bin = "";
        for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
        return { b64: btoa(bin) };
      })()`,
    returnByValue: true, awaitPromise: true,
  });
  } catch (e) {
    // timeout CDP ou websocket coupé : erreur transitoire pour la boucle de retries.
    return { error: "eval:" + e.message };
  }
  const v = r.result?.result?.value;
  if (v === undefined) {
    // promesse rejetée côté page (ex. fetch en erreur, JSON invalide)
    const ex = r.result?.exceptionDetails;
    return { error: "js:" + String(ex?.exception?.description || ex?.text || "inconnu").slice(0, 140) };
  }
  return v;
};

let ok = 0, skip = 0, fail = 0;
for (const [cat, slug, platform, game] of selection) {
  const dest = join(ROMS, platform, game);
  const need = expected.get(`${platform}/${game}`) || 1;
  const keepZip = KEEP_ZIP_PLATFORMS.has(platform);
  const archivePath = join(dest, `${slug}.zip`);
  try {
    const alreadyPresent = keepZip
      ? existsSync(archivePath)
      : readdirSync(dest).filter((f) => !f.endsWith(".m3u")).length >= need;
    if (alreadyPresent) {
      console.log(`SKIP  [${platform}/${game}] déjà présent${keepZip ? "" : ` (${need} disque(s))`}`); skip++; continue;
    }
  } catch {}
  const id = ids.get(slug);
  if (!id || id === "FAIL") { console.log(`ERREUR id: ${slug}`); fail++; continue; }
  let z = null;
  for (let attempt = 0; attempt < 10; attempt++) {
    z = await fetchZip(id);
    if (z && z.b64) break;
    const wait = String(z?.error || "").startsWith("blocked:") ? Number(String(z.error).split(":")[1]) : 30;
    console.log(`  attente ${wait}s (${z?.error}) ${slug}`);
    await new Promise((r) => setTimeout(r, wait * 1000));
  }
  if (!z || !z.b64) { console.log(`ERREUR téléchargement (${z?.error}): ${slug}`); fail++; continue; }
  mkdirSync(dest, { recursive: true });
  const zipPath = join("/tmp", `pe-cdp-${process.pid}.zip`);
  writeFileSync(zipPath, Buffer.from(z.b64, "base64"));
  if (keepZip) {
    const valid = await new Promise((res) => execFile("unzip", ["-tq", zipPath], (error) => res(!error)));
    if (!valid) {
      console.log(`ERREUR archive invalide: ${slug}`);
      rmSync(zipPath, { force: true });
      fail++;
      continue;
    }
    copyFileSync(zipPath, archivePath);
    rmSync(zipPath);
    console.log(`OK  [${platform}/${game}] ${slug}.zip (archive conservée)`);
  } else {
    await new Promise((res) => execFile("unzip", ["-o", "-q", zipPath, "-d", dest], res));
    rmSync(zipPath);
    console.log(`OK  [${platform}/${game}] ${slug}`);
  }
  ok++;
  await new Promise((r) => setTimeout(r, 4000)); // politesse : limites par minute du site
}
// m3u pour les jeux multi-disques (comme les salves précédentes) : un nom de
// fichier par ligne, trié (les disques « Disk N of M » se trient lexicographiquement).
for (const [key, n] of expected) {
  const [platform, game] = key.split("/");
  if (n < 2 || KEEP_ZIP_PLATFORMS.has(platform)) continue;
  const dest = join(ROMS, platform, game);
  let files;
  try { files = readdirSync(dest).filter((f) => !f.endsWith(".m3u")).sort(); } catch { continue; }
  if (files.length !== n) continue;
  const m3u = join(dest, `${game}.m3u`);
  if (!readdirSync(dest).includes(`${game}.m3u`)) {
    writeFileSync(m3u, files.join("\n") + "\n");
    console.log(`M3U [${platform}/${game}] (${n} disques)`);
  }
}

console.log(`---\nOK : ${ok} / ${selection.length}   (SKIP : ${skip}, ERREUR : ${fail})`);
ws.close();
child.kill();
process.exit(0);