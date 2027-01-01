/* Cámara con varios lectores a la vez. Uno (el vigía) mira a todos para saber quién llega y quién se va;
   los demás siguen a una sola persona cada uno, en paralelo, para que los golpes no lleguen tarde. Nada sale del equipo. */
const crea = (op) => new Promise((r, x) => {
  const w = new Worker(new URL("./lector4.js", import.meta.url), { type: "module" }),
    no = (m) => {
      w.terminate();
      x(new Error(m));
    };
  w.onmessage = (e) => (e.data.listo ? r(w) : e.data.error && no(e.data.error));
  w.onerror = (e) => no(e.message);
  setTimeout(() => no("tardó demasiado"), 40000);
  w.postMessage({ abre: new URL("./lib", location.href).href, ...op });
});
export class Ojos {
  constructor(video, op = {}) {
    this.ancho = op.ancho || 2.15;
    this.metros = !!op.metros;
    this.v = video;
    this.S = [];
    this.ms = 0;
    this.lecturas = 0;
    const n = navigator.hardwareConcurrency || 4,
      m = navigator.deviceMemory || 8,
      tel = navigator.maxTouchPoints > 1 && Math.min(screen.width, screen.height) < 600;
    this.cupo = tel ? (n >= 8 && m >= 6 ? 2 : 0) : n >= 8 ? 4 : n >= 6 ? 2 : 0;
    this.nuevo();
  }
  nuevo() {
    this.visto = -1;
    this.tv = 0;
    this.ant = 0;
    for (const s of this.S) {
      s.id = 0;
      s.ocupado = 0;
      s.ant = 0;
    }
    this.vo = 0;
  }
  async prepara() {
    if (!this.vigia) {
      this.vigia = await crea({ n: 4 });
      this.vigia.onmessage = (e) => this.llegaV(e.data);
    }
  }
  async suma() {
    if (this.sumando || this.S.length >= this.cupo) return;
    this.sumando = true;
    try {
      const w = await crea({ n: 1 }), s = { w, id: 0, ocupado: 0, ant: 0, mal: 0, z: null };
      w.onmessage = (e) => this.llegaS(s, e.data);
      this.S.push(s);
    } catch (e) {
      this.cupo = this.S.length;
      console.warn(String(e));
    }
    this.sumando = false;
  }
  foto(z, an) {
    const v = this.v,
      sx = z[0] * v.videoWidth,
      sw = (z[1] - z[0]) * v.videoWidth,
      al = Math.round((an * v.videoHeight) / sw),
      k = an + "x" + al;
    let l = (this.L ||= new Map()).get(k);
    if (!l) {
      if (this.L.size > 12) this.L.clear();
      const o = new OffscreenCanvas(an, al);
      l = o.getContext("2d", { willReadFrequently: true });
      this.L.set(k, l);
    }
    l.drawImage(v, sx, 0, sw, v.videoHeight, 0, 0, an, al);
    return l.getImageData(0, 0, an, al);
  }
  /* En cada cuadro: reparte la imagen más nueva entre los lectores desocupados */
  mira(J, W) {
    const v = this.v, t = performance.now();
    if (!this.vigia || v.readyState < 2) return;
    const nueva = v.currentTime !== this.visto;
    if (!nueva) return;
    this.visto = v.currentTime;
    if (J.length > this.S.length) this.suma();
    for (const s of this.S) if (s.id && !J.some((j) => j.id === s.id)) s.id = 0;
    for (const j of J) if (!this.S.some((s) => s.id === j.id)) {
      const s = this.S.find((q) => !q.id);
      if (s) Object.assign(s, { id: j.id, z: null, mal: 0, ant: 0 });
    }
    for (const s of this.S) {
      if (!s.id || (s.ocupado && t - s.ocupado < 2500)) continue;
      const j = J.find((q) => q.id === s.id);
      const c = 1 - j.rx / W,
        m = Math.max(0.11, (j.u * this.ancho) / W),
        a = Math.max(0, c - m),
        b = Math.min(1, c + m);
      if (!s.z || Math.abs(c - s.c) > m * 0.28 || Math.abs(m - s.m) > m * 0.22) {
        s.z = [a, b];
        s.c = c;
        s.m = m;
      }
      s.ocupado = t;
      const img = this.foto(s.z, 288);
      s.w.postMessage({ img, t, m: this.metros }, [img.data.buffer]);
    }
    const solos = J.some((j) => !this.S.some((s) => s.id === j.id)) || !J.length,
      cada = solos ? 0 : J.length > 3 ? 1600 : 800;
    if ((!this.vo || t - this.vo > 3000) && t - this.tv > cada) {
      this.tv = this.vo = t;
      const img = this.foto([0, 1], v.videoWidth >= v.videoHeight ? 576 : 384);
      this.vigia.postMessage({ img, t, m: this.metros }, [img.data.buffer]);
    }
  }
  llegaV(q) {
    this.vo = 0;
    if (q.error) return console.warn(q.error);
    const dt = this.ant ? Math.min(0.3, Math.max(0.012, (q.t - this.ant) / 1000)) : 0.05;
    this.ant = q.t;
    this.msV = q.ms;
    this.todos?.(q.P, dt, q.W);
  }
  llegaS(s, q) {
    s.ocupado = 0;
    if (q.error) return console.warn(q.error);
    this.ms += (q.ms - this.ms) * 0.08;
    this.lecturas++;
    if (!s.id || !s.z) return;
    const dt = s.ant ? Math.min(0.3, Math.max(0.012, (q.t - s.ant) / 1000)) : 0.05, [a, b] = s.z, P = q.P[0];
    const ok = P && this.uno?.(s.id, P.map((p) => ({ ...p, x: a + p.x * (b - a) })), dt, q.W?.[0]);
    if (ok) {
      s.ant = q.t;
      s.mal = 0;
    } else if (++s.mal > 6) { s.id = 0; }
  }
}
