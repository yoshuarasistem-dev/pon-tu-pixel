// node foto.mjs PAGINA SALIDA s1 s2 ... : fotos sueltas de una pagina
import { spawn } from "child_process";
import fs from "fs";
import os from "os";
import path from "path";
const [pag, out, ...ts] = process.argv.slice(2), P = 9900 + (process.pid % 90);
const perfil = fs.mkdtempSync(path.join(os.tmpdir(), "cap-"));
const e = spawn("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", ["--headless=new", "--mute-audio", "--no-first-run", "--use-angle=d3d11", "--ignore-gpu-blocklist", `--remote-debugging-port=${P}`, `--user-data-dir=${perfil}`, "--window-size=1280,720", "about:blank"], { stdio: "ignore" });
const zz = m => new Promise(r => setTimeout(r, m));
let ws, id = 0;
const W = {};
try {
  let L;
  for (let i = 0; i < 60 && !L; i++) {
    await zz(300);
    try { L = (await (await fetch(`http://127.0.0.1:${P}/json`)).json()).find(x => x.type === "page") } catch { }
  }
  ws = new WebSocket(L.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (W[d.id]) {
      W[d.id](d);
      delete W[d.id]
    }
  };
  const cmd = (method, params = {}) => new Promise(r => {
    W[++id] = r;
    ws.send(JSON.stringify({ id, method, params }))
  }),
    ev = async x => {
      const r = (await cmd("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true })).result;
      if (r.exceptionDetails) throw Error(JSON.stringify(r.exceptionDetails).slice(0, 900));
      return r.result.value
    };
  await cmd("Page.navigate", { url: `http://127.0.0.1:8141/${pag}${pag.includes("?") ? "&" : "?"}ver` });
  for (let i = 0; i < 60; i++) {
    await zz(500);
    if (await ev("!!window.pronto").catch(() => 0)) break
  }
  await ev("pronto.then(()=>1)");
  console.log(await ev("document.getElementById('t')?.textContent||''"));
  for (const [i, t] of ts.entries()) {
    const d = await ev(`(window.CUENTA=1,dib(${t}),c.toDataURL("image/jpeg",.92))`);
    fs.writeFileSync(`${out}_${String(i).padStart(2, "0")}.jpg`, Buffer.from(d.split(",")[1], "base64"));
    const q = await ev("JSON.stringify(window.CUENTA)");
    if (q !== "1") console.log(t, "personas en cuadro, pixeles con gente", q)
  }
  console.log("error gl", await ev("g.getError()"))
} finally {
  ws?.close();
  e.kill()
}
