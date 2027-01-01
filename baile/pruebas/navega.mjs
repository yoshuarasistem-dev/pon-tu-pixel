// Navegador de prueba compartido: abre una pagina local como celular o computadora. No sube nada.
import { spawn } from "child_process";
import fs from "fs";
import os from "os";
import path from "path";
import http from "http";
const TI = {
  ".html": "text/html",
  ".js": "text/javascript",
  ".jpg": "image/jpeg",
  ".png": "image/png",
  ".webp": "image/webp",
  ".mp4": "video/mp4",
  ".wasm": "application/wasm",
  ".css": "text/css",
  ".fig": "application/octet-stream"
};
export const zz = m => new Promise(r => setTimeout(r, m));
export async function abre({ raiz = "../", ruta = "web/index.html", w = 1280, h = 720, tel = false, freno = 1, args = [] }) {
  const sv = http.createServer((q, r) => {
    let f = path.join(raiz, decodeURIComponent(q.url.split("?")[0]));
    if (f.endsWith(path.sep)) f += "index.html";
    if (!f.startsWith(path.normalize(raiz)) || !fs.existsSync(f)) {
      r.writeHead(404);
      return r.end()
    }
    r.writeHead(200, { "content-type": TI[path.extname(f)] || "application/octet-stream", "content-length": fs.statSync(f).size });
    fs.createReadStream(f).pipe(r)
  });
  await new Promise(r => sv.listen(0, "127.0.0.1", r));
  const P = 9900 + Math.floor(Math.random() * 900),
    perfil = fs.mkdtempSync(path.join(os.tmpdir(), "lc-")),
    e = spawn("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", ["--headless=new", "--mute-audio", "--no-first-run", "--use-angle=d3d11", "--ignore-gpu-blocklist", "--autoplay-policy=no-user-gesture-required", "--disable-features=CalculateNativeWinOcclusion", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", "--disable-background-timer-throttling", ...args, `--remote-debugging-port=${P}`, `--user-data-dir=${perfil}`, `--window-size=${w},${h}`, "about:blank"], { stdio: "ignore" });
  let L, ws, id = 0;
  const W = {}, err = [];
  for (let i = 0; i < 60 && !L; i++) {
    await zz(250);
    try { L = (await (await fetch(`http://127.0.0.1:${P}/json`)).json()).find(x => x.type === "page") } catch { }
  }
  ws = new WebSocket(L.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  ws.onmessage = m => {
    const d = JSON.parse(m.data);
    if (W[d.id]) {
      W[d.id](d);
      delete W[d.id]
    } else if (d.method === "Runtime.exceptionThrown") err.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text); else if (d.method === "Runtime.consoleAPICalled" && /error|warn/.test(d.params.type)) err.push(d.params.args.map(a => a.value || a.description).join(" ")); else if (d.method === "Log.entryAdded" && d.params.entry.level === "error") err.push(d.params.entry.text + " " + (d.params.entry.url || ""))
  };
  const cmd = (method, params = {}) => new Promise(r => {
    W[++id] = r;
    ws.send(JSON.stringify({ id, method, params }))
  }),
    ev = async x => {
      const r = (await cmd("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true, userGesture: true })).result;
      if (r.exceptionDetails) throw Error(JSON.stringify(r.exceptionDetails).slice(0, 700));
      return r.result.value
    };
  for (const x of ["Runtime", "Page", "Log"]) await cmd(x + ".enable");
  await cmd("Emulation.setFocusEmulationEnabled", { enabled: true });
  await cmd("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: tel ? 2.5 : 1, mobile: tel });
  if (tel) await cmd("Emulation.setTouchEmulationEnabled", { enabled: true });
  await cmd("Emulation.setCPUThrottlingRate", { rate: freno });
  await cmd("Page.navigate", { url: `http://127.0.0.1:${sv.address().port}/${ruta}` });
  return {    
cmd, ev, err, foto: async f => fs.writeFileSync(f, Buffer.from((await cmd("Page.captureScreenshot", { format: "jpeg", quality: 88 })).result.data, "base64")), cierra: async () => {
      ws.close();
      e.kill();
      sv.close();
      await zz(700);
      try { fs.rmSync(perfil, { recursive: true, force: true }) } catch { }
    }  
}
}
