/* Sonido del concierto, hecho con cuentas: no usa ni un archivo de audio.
   Todo lo que toca la gente combina con el acorde del momento, así nadie desafina. */
const TAU = Math.PI * 2,
  hz = (n) => 440 * 2 ** ((n - 69) / 12),
  PENTA = [57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84];
const AC = { Am: [45, 0, 3, 7], F: [41, 0, 4, 7], C: [48, 0, 4, 7], G: [43, 0, 4, 7], Dm: [50, 0, 3, 7], Em: [40, 0, 3, 7] };
/* Cada renglón son los 16 pasos de un compás; el número es la fuerza (0 a 9). */
export const RITMOS = {
  cumbia: { n: "Cumbia", bpm: 94, ac: ["Am", "Am", "Dm", "G", "C", "F", "G", "Am"], bateria: { bombo: "8000000080000000", tambor: "0000006000000067", contratiempo: "0040004000400040", tarola: "0000300000003000" }, maracas: "7045704570457045", bajo: [[0, 0], [8, 2], [12, 1]], guitarra: [4, 12, 6, 14], piano: [2, 6, 10, 14] },
  rock: { n: "Rock", bpm: 116, ac: ["Am", "F", "C", "G"], bateria: { bombo: "9000009090000000", tarola: "0000900000009000", contratiempo: "7050705070507050" }, maracas: "0000000000000000", bajo: [[0, 0], [2, 0], [4, 0], [6, 0], [8, 0], [10, 0], [12, 1], [14, 2]], guitarra: [0, 3, 6, 8, 11, 14], piano: [0, 8] },
  calma: { n: "Calma", bpm: 78, ac: ["Am", "F", "C", "G"], bateria: { bombo: "7000000050000000", tarola: "0000000040000000", contratiempo: "3000300030003000" }, maracas: "2020202020202020", bajo: [[0, 0], [10, 1]], guitarra: [0, 8], piano: [0, 3, 6, 9, 12] },
};
export const ORDEN = ["cumbia", "rock", "calma"];
export class Sonido {
  constructor(A, salida) {
    this.A = A;
    this.ritmo = "cumbia";
    this.acompana = true;
    this.faltan = new Set();
    this.mem = new Map();
    this.vientos = new Map();
    this.k = 0;
    this.sig = A.currentTime + 0.12;
    this.pulsos = [];
    this.hechas = [];
    const m = (this.sal = A.createGain()),
      co = A.createDynamicsCompressor(),
      t = A.createWaveShaper(),
      x = new Float32Array(2049);
    m.gain.value = 0.8;
    co.threshold.value = -16;
    co.ratio.value = 3.5;
    co.attack.value = 0.004;
    co.release.value = 0.16;
    for (let i = 0; i < 2049; i++) {
      const v = (i - 1024) / 1024;
      x[i] = Math.tanh(v * 1.25) * 0.93;
    }
    t.curve = x;
    m.connect(co);
    co.connect(t);
    t.connect(A.destination);
    if (salida) t.connect(salida);
    this.fin = t;
    const n = (A.sampleRate * 1.9) | 0, b = A.createBuffer(2, n, A.sampleRate);
    for (let q = 0; q < 2; q++) {
      const d = b.getChannelData(q);
      let lp = 0;
      for (let i = 0; i < n; i++) {
        lp += (Math.random() * 2 - 1 - lp) * (0.75 - (0.5 * i) / n);
        d[i] = lp * (1 - i / n) ** 2.8 * Math.min(1, i / 300);
      }
    }
    const r = A.createConvolver();
    r.buffer = b;
    this.eco = A.createGain();
    this.eco.gain.value = 0.34;
    this.eco.connect(r);
    r.connect(m);
    this.banda = A.createGain();
    this.banda.gain.value = 0.0001;
    this.banda.connect(m);
  }
  buf(k, s, f) {
    if (this.mem.has(k)) return this.mem.get(k);
    const sr = this.A.sampleRate, n = (sr * s) | 0, b = this.A.createBuffer(1, n, sr), x = b.getChannelData(0);
    f(x, n, sr);
    let p = 1e-6;
    for (const v of x) p = Math.max(p, Math.abs(v));
    for (let i = 0; i < n; i++) x[i] *= (0.9 / p) * Math.min(1, (n - i) / 400);
    this.mem.set(k, b);
    return b;
  }
  golpe(p) {
    const R = () => Math.random() * 2 - 1;
    return {
      bombo: () => this.buf(p, 0.5, (x, n, sr) => {
        let f = 0;
        for (let i = 0; i < n; i++) {
          const t = i / sr;
          f += (46 + 120 * Math.exp(-t * 34)) / sr;
          x[i] = Math.sin(TAU * f) * Math.exp(-t * 7.5) + R() * Math.exp(-t * 420) * 0.25;
        }
      }),
      tarola: () => this.buf(p, 0.3, (x, n, sr) => {
        let a = 0;
        for (let i = 0; i < n; i++) {
          const t = i / sr, r = R();
          a += (r - a) * 0.35;
          x[i] = (r - a) * Math.exp(-t * 17) * 0.8 + (Math.sin(TAU * 188 * t) + 0.6 * Math.sin(TAU * 331 * t)) * Math.exp(-t * 26) * 0.6;
        }
      }),
      tambor: () => this.buf(p, 0.5, (x, n, sr) => {
        let f = 0;
        for (let i = 0; i < n; i++) {
          const t = i / sr;
          f += (128 + 58 * Math.exp(-t * 22)) / sr;
          x[i] = (Math.sin(TAU * f) + 0.28 * Math.sin(TAU * f * 1.52)) * Math.exp(-t * 9) + R() * Math.exp(-t * 190) * 0.18;
        }
      }),
      contratiempo: () => this.metal(p, 0.11, 46), platillo: () => this.metal(p, 1.7, 2.6), maraca: () => this.buf(p, 0.11, (x, n, sr) => {
        let a = 0;
        for (let i = 0; i < n; i++) {
          const t = i / sr, r = R();
          a += (r - a) * 0.5;
          x[i] = (r - a) * Math.min(1, t * 90) * Math.exp(-t * 48);
        }
      })
    }[p]();
  }
  metal(k, s, d) {
    return this.buf(k, s, (x, n, sr) => {
      const F = [3217, 4391, 5563, 6871, 7919, 9241];
      let a = 0;
      for (let i = 0; i < n; i++) {
        const t = i / sr;
        let q = 0;
        for (const f of F) q += Math.sin(TAU * f * t + 3 * Math.sin(TAU * f * 0.413 * t));
        const r = Math.random() * 2 - 1;
        a += (r - a) * 0.6;
        x[i] = (q * 0.1 + (r - a) * 0.8) * (Math.exp(-t * d) + 0.35 * Math.exp(-t * d * 6));
      }
    });
  }
  /* Cuerda pulsada de Karplus y Strong */
  cuerda(n, v) {
    const G = { guitarra: [2.2, 0.5, 1], bajo: [1.7, 0.2, 0.9] }[v];
    return this.buf(v + n, G[0], (x, N, sr) => {
      const f = hz(n), real = sr / f - 0.5, p = Math.floor(real), fr = real - p, r = new Float32Array(p + 1);
      let u = 0, m = 0;
      for (let i = 0; i <= p; i++) {
        u += (Math.random() * 2 - 1 - u) * G[1];
        r[i] = u;
        m += u;
      }
      for (let i = 0; i <= p; i++) r[i] -= m / (p + 1);
      const g = Math.exp(-6 / (f * G[0] * G[2]));
      let j = 0, pr = 0;
      for (let i = 0; i < N; i++) {
        const y = r[j] * (1 - fr) + r[(j + 1) % (p + 1)] * fr, q = (y + pr) * 0.5 * g;
        pr = y;
        r[j] = q;
        j = (j + 1) % (p + 1);
        x[i] = q * Math.min(1, i / 30) + (v === "bajo" ? Math.sin((TAU * f * i) / sr) * Math.exp((-i / sr) * 2.6) * 0.12 : 0);
      }
    });
  }
  piano(n) {
    return this.buf("piano" + n, 2.1, (x, N, sr) => {
      const f = hz(n);
      for (let h = 1; h <= 10; h++) {
        const fh = f * h * Math.sqrt(1 + 0.00035 * h * h);
        if (fh > sr * 0.45) break;
        const a = (1 / h ** 1.25) * (h === 7 ? 0.3 : 1), d = 1.5 + h * 0.75 + (n - 60) * 0.03, w = (TAU * fh) / sr;
        for (let i = 0; i < N; i++) x[i] += Math.sin(w * i) * a * Math.exp((-i / sr) * d);
      }
      for (let i = 0; i < 700; i++) x[i] = x[i] * Math.min(1, i / 90) + (Math.random() * 2 - 1) * 0.05 * (1 - i / 700);
    });
  }
  suelta(b, f, pan, cuando, bus, eco = 0.5, tono = 1) {
    const A = this.A, s = A.createBufferSource(), g = A.createGain(), p = A.createStereoPanner();
    s.buffer = b;
    s.playbackRate.value = tono;
    g.gain.value = f;
    p.pan.value = Math.max(-0.75, Math.min(0.75, pan));
    s.connect(g);
    g.connect(p);
    p.connect(bus);
    if (eco) {
      const e = A.createGain();
      e.gain.value = eco * (bus === this.banda ? this.banda.gain.value : 1);
      p.connect(e);
      e.connect(this.eco);
      s.onended = () => {
        p.disconnect();
        e.disconnect();
      };
    }
    s.start(Math.max(cuando, A.currentTime));
  }
  get R() { return RITMOS[this.ritmo]; }
  get paso16() { return 60 / this.R.bpm / 4; }
  acorde(k = this.k) { return AC[this.R.ac[Math.floor(k / 16) % this.R.ac.length]]; }
  escalera(ac, de, n) {
    const L = [];
    for (let o = -1; o < 5; o++) for (const q of ac.slice(1)) {
      const m = ac[0] + q + o * 12;
      if (m >= de) L.push(m);
    }
    return L.slice(0, n);
  }
  nota(inst, pieza, traste = 0, k) {
    const a = this.acorde(k);
    return inst === "guitarra" ? this.escalera(a, 45, 14)[pieza + traste] : inst === "bajo" ? this.escalera(a, 31, 9)[pieza + (traste >> 1)] : inst === "piano" ? PENTA[pieza + 1] : PENTA[pieza + 2];
  }
  /* Lo que toca una persona. x va de 0 a 1. */
  toca(inst, pieza, f, x = 0.5, o = {}) {
    const c = (o.cuando || this.A.currentTime) + (o.tarda || 0),
      p = x * 1.3 - 0.65,
      bus = o.bus || this.sal,
      k = o.k ?? this.k;
    if (inst === "bateria" || inst === "maracas") {
      const q = { bombo: [1, 0.05], tarola: [0.62, 0.4], tambor: [0.72, 0.4], contratiempo: [0.3, 0.2], platillo: [0.36, 0.6], maraca: [0.42, 0.3] }[pieza];
      this.suelta(this.golpe(pieza), f * q[0], p, c, bus, q[1], 0.97 + Math.random() * 0.06);
      return pieza;
    }
    const n = this.nota(inst, pieza, o.traste, k);
    if (inst === "guitarra") this.suelta(this.cuerda(n, "guitarra"), f * 0.36, p, c, bus, 0.5); else if (inst === "bajo") this.suelta(this.cuerda(n, "bajo"), f * 0.78, p, c, bus, 0.1); else if (inst === "piano") {
      this.suelta(this.piano(n), f * 0.44, p, c, bus, 0.55);
      if (!o.solo) this.suelta(this.piano(n - 12), f * 0.16, p, c, bus, 0.4);
    }
    return n;
  }
  /* Trompeta: suena mientras la mano está arriba. n = null la calla. */
  viento(id, n, x = 0.5) {
    const A = this.A, t = A.currentTime;
    let v = this.vientos.get(id);
    if (n === null || n === undefined) {
      if (v && v.on) {
        v.on = false;
        v.g.gain.cancelScheduledValues(t);
        v.g.gain.setTargetAtTime(0, t, 0.06);
      }
      return;
    }
    if (!v) {
      const o = A.createOscillator(),
        o2 = A.createOscillator(),
        l = A.createBiquadFilter(),
        g = A.createGain(),
        p = A.createStereoPanner(),
        vi = A.createOscillator(),
        vg = A.createGain();
      o.type = o2.type = "sawtooth";
      o2.detune.value = 6;
      l.type = "lowpass";
      l.Q.value = 1.4;
      l.frequency.value = 900;
      g.gain.value = 0;
      vi.frequency.value = 5.3;
      vg.gain.value = 7;
      vi.connect(vg);
      vg.connect(o.detune);
      vg.connect(o2.detune);
      const h = A.createGain();
      h.gain.value = 0.5;
      o.connect(l);
      o2.connect(h);
      h.connect(l);
      l.connect(g);
      g.connect(p);
      p.connect(this.sal);
      p.connect(this.eco);
      o.start();
      o2.start();
      vi.start();
      v = { o, o2, l, g, p, on: false, n: -1 };
      this.vientos.set(id, v);
    }
    const m = PENTA[n + 2], f = hz(m);
    v.p.pan.setTargetAtTime(x * 1.2 - 0.6, t, 0.1);
    if (v.n !== n || !v.on) {
      for (const o of [v.o, v.o2]) v.on ? o.frequency.setTargetAtTime(f, t, 0.018) : o.frequency.setValueAtTime(f, t);
      v.g.gain.cancelScheduledValues(t);
      v.g.gain.setTargetAtTime(0.15, t, 0.022);
      v.g.gain.setTargetAtTime(0.105, t + 0.12, 0.2);
      v.l.frequency.cancelScheduledValues(t);
      v.l.frequency.setTargetAtTime(Math.min(5200, f * 6.5), t, 0.03);
      v.l.frequency.setTargetAtTime(Math.min(3600, f * 4), t + 0.12, 0.18);
    }
    v.n = n;
    v.on = true;
  }
  quita(id) { this.viento(id, null); }
  /* La banda de Lupe: toca lo que nadie escogió. Programa un poco por adelantado. */
  tic(suena = true, hasta = this.A.currentTime + 0.14) {
    const A = this.A;
    if (this.sig < A.currentTime - 0.4) this.sig = A.currentTime + 0.05;
    this.banda.gain.setTargetAtTime(suena && this.acompana ? 0.5 : 0.0001, A.currentTime, 0.35);
    while (this.sig < hasta) {
      const R = this.R,
        k = this.k,
        i = k % 16,
        c = this.sig,
        bus = this.banda,
        a = this.acorde(k),
        F = this.faltan,
        S = suena && this.acompana,
        di = (inst) => this.hechas.push({ inst, t: c });
      this.pulsos.push({ t: c, k });
      if (S && F.has("bateria")) for (const [p, s] of Object.entries(R.bateria)) if (+s[i]) {
        this.toca("bateria", p, +s[i] / 9, 0.5, { cuando: c, bus, k });
        if (p !== "contratiempo") di("bateria");
      }
      if (S && F.has("maracas") && +R.maracas[i]) {
        this.toca("maracas", "maraca", +R.maracas[i] / 11, 0.8, { cuando: c, bus, k });
        di("maracas");
      }
      if (S && F.has("bajo")) for (const [q, g] of R.bajo) if (q === i) {
        const n = this.escalera(a, 31, 4)[g];
        this.suelta(this.cuerda(n, "bajo"), 0.85, 0, c, bus, 0.05);
        di("bajo");
      }
      if (S && F.has("guitarra") && R.guitarra.includes(i)) {
        this.escalera(a, 52, 4).forEach((n, q) => this.suelta(this.cuerda(n, "guitarra"), 0.2, -0.35, c + q * 0.012, bus, 0.35));
        di("guitarra");
      }
      if (S && F.has("piano") && R.piano.includes(i)) {
        const L = this.escalera(a, 60, 4), q = R.piano.indexOf(i);
        this.suelta(this.piano(L[q % 4]), 0.3, 0.35, c, bus, 0.5);
        if (!q) this.suelta(this.piano(L[2]), 0.2, 0.35, c, bus, 0.5);
        di("piano");
      }
      this.k++;
      this.sig += this.paso16;
    }
    if (this.pulsos.length > 90) this.pulsos.splice(0, 40);
    if (this.hechas.length > 300) this.hechas.splice(0, 120);
  }
  /* compás en este momento, para que la imagen lata con la música */
  pulso() {
    const t = this.A.currentTime;
    let p = null;
    for (const q of this.pulsos) if (q.t <= t) p = q;
    return p ? { k: p.k, f: Math.min(1, (t - p.t) / this.paso16) } : { k: 0, f: 0 };
  }
}
