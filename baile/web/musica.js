/* Tres canciones hechas con cuentas, sin archivos de audio. Van amarradas al baile: un bloque de 8 tiempos por paso. */
import { Sonido } from "./sonido.js";
import { ENTRA, BLOQUE, BAILES } from "./pasos.js";
const TAU = Math.PI * 2,
  hz = (n) => 440 * 2 ** ((n - 69) / 12),
  ACO = { Am: [45, 0, 3, 7], F: [41, 0, 4, 7], C: [48, 0, 4, 7], G: [43, 0, 4, 7], Dm: [50, 0, 3, 7], E: [40, 0, 4, 7] };
/* Melodía: [paso de 16, nota, largo] por compás. A = estrofa, B = coro */
export const CANCIONES = {
  cumbia: {
    n: "Cumbia de la Pista", bpm: 100, voz: "acordeon", col: ["#ffb02e", "#ff5f8f", "#4fe3f5"], acA: ["Am", "E", "E", "Am"], acB: ["F", "C", "E", "Am"],
    A: [[[0, 76, 2], [3, 76, 1], [4, 77, 2], [6, 76, 2], [8, 74, 2], [10, 72, 2], [12, 71, 3]], [[0, 71, 2], [3, 71, 1], [4, 72, 2], [6, 71, 2], [8, 69, 2], [10, 68, 4]], [[0, 74, 2], [3, 74, 1], [4, 76, 2], [6, 74, 2], [8, 72, 2], [10, 71, 2], [12, 68, 3]], [[0, 72, 2], [3, 71, 1], [4, 69, 6], [12, 64, 2], [14, 68, 2]]],
    B: [[[0, 81, 3], [4, 79, 2], [6, 77, 2], [8, 76, 3], [12, 77, 2], [14, 79, 2]], [[0, 79, 3], [4, 76, 2], [6, 74, 2], [8, 72, 6]], [[0, 80, 3], [4, 77, 2], [6, 76, 2], [8, 74, 3], [12, 72, 2], [14, 71, 2]], [[0, 69, 4], [6, 76, 2], [8, 69, 5]]],
    bombo: "9000000090000000", caja: "0000500000005000", tambor: "0000007000000078", plato: "0050005000500050", guiro: "7045704570457045", bajo: [[0, 0], [8, 2], [12, 1]], rasgo: [4, 12]
  },
  neon: {
    n: "Luz de Neón", bpm: 114, voz: "sinte", col: ["#ff5f8f", "#8f7bff", "#4fe3f5"], acA: ["Am", "F", "C", "G"], acB: ["F", "G", "Am", "Am"],
    A: [[[0, 69, 1], [2, 72, 1], [3, 74, 2], [6, 76, 3], [10, 74, 1], [12, 72, 2], [14, 69, 1]], [[0, 69, 1], [2, 72, 1], [3, 74, 2], [6, 77, 3], [10, 76, 1], [12, 74, 2]], [[0, 67, 1], [2, 72, 1], [3, 74, 2], [6, 76, 3], [10, 79, 1], [12, 76, 2]], [[0, 74, 3], [4, 71, 3], [8, 74, 3], [12, 71, 2], [14, 67, 1]]],
    B: [[[0, 81, 6], [8, 79, 3], [12, 77, 3]], [[0, 79, 6], [8, 77, 3], [12, 74, 3]], [[0, 76, 6], [8, 72, 3], [12, 76, 3]], [[0, 81, 8], [12, 79, 2], [14, 76, 2]]],
    bombo: "9000900090009000", caja: "0000800000008000", tambor: "0000000000000000", plato: "2060206020602060", guiro: "0000000000000000", bajo: [[0, 0], [2, 3], [4, 0], [6, 3], [8, 0], [10, 3], [12, 0], [14, 3]], rasgo: [2, 5, 7, 10, 13, 15]
  },
  salta: {
    n: "Salta", bpm: 126, voz: "sinte", col: ["#8dff8a", "#4fe3f5", "#ffb02e"], acA: ["C", "G", "Am", "F"], acB: ["C", "G", "Am", "F"],
    A: [[[0, 76, 1], [3, 76, 1], [6, 79, 1], [8, 76, 1], [11, 74, 1], [14, 72, 1]], [[0, 74, 1], [3, 74, 1], [6, 79, 1], [8, 74, 1], [11, 71, 1], [14, 67, 1]], [[0, 72, 1], [3, 72, 1], [6, 76, 1], [8, 72, 1], [11, 71, 1], [14, 69, 1]], [[0, 69, 1], [3, 72, 1], [6, 77, 1], [8, 76, 1], [11, 74, 1], [14, 72, 1]]],
    B: [[[0, 84, 3], [4, 83, 2], [6, 79, 2], [8, 76, 4], [12, 79, 3]], [[0, 83, 3], [4, 79, 2], [6, 74, 2], [8, 71, 4], [12, 74, 3]], [[0, 81, 3], [4, 79, 2], [6, 76, 2], [8, 72, 4], [12, 76, 3]], [[0, 77, 3], [4, 76, 2], [6, 74, 2], [8, 72, 6]]],
    bombo: "9000900090009000", caja: "0000800000008000", tambor: "0000000000000050", plato: "0070007000700070", guiro: "3020302030203020", bajo: [[0, 0], [3, 0], [6, 0], [8, 0], [11, 0], [14, 1]], rasgo: [0, 3, 6, 8, 11, 14]
  },
};
/* Bloques: sin = sin melodía, A y B, calla = baja la batería */
const PARTES = ["sin", "A", "A", "A", "B", "B", "A", "A", "calla", "calla", "B", "B", "A", "B"];
export class Musica extends Sonido {
  constructor(A, salida) {
    super(A, salida);
    this.fila = [];
    this.sal.gain.value = 0.68;
  }
  get C() { return CANCIONES[this.cual]; }
  get neg() { return 60 / this.C.bpm; }
  onda(voz, n, l) {
    const s = l * (this.neg / 4) + 0.16;
    return this.buf(voz + n + "-" + l + this.cual, s, (x, N, sr) => {
      const f = hz(n), fi = (s - 0.16) * sr;
      let lp = 0, lp2 = 0;
      for (let i = 0; i < N; i++) {
        const t = i / sr,
          e = Math.min(1, i / (sr * 0.008)) * (i < fi ? 1 - 0.3 * (i / fi) : 0.7 * Math.exp((-(i - fi) / sr) * 30));
        let v = 0;
        if (voz === "acordeon") {
          const w = f * (1 + 0.0025 * Math.sin(TAU * 5.2 * t));
          for (const [d, a] of [[1, 1], [1.006, 0.7], [2.004, 0.35]]) for (let h = 1; h < 9; h++) if (f * d * h < sr * 0.42) v += (Math.sin(TAU * w * d * h * t) * a) / h ** (h % 2 ? 0.9 : 1.5);
          v *= 0.3;
        } else {
          for (const d of [0.997, 1.004]) {
            const p = (f * d * t) % 1, dt = (f * d) / sr;
            let q = 2 * p - 1;
            if (p < dt) {
              const z = p / dt;
              q -= z + z - z * z - 1;
            } else if (p > 1 - dt) {
              const z = (p - 1) / dt;
              q -= z * z + z + z + 1;
            }
            v += q * 0.5;
          }
          const c = Math.min(0.9, 0.06 + 0.5 * Math.exp(-t * 9));
          lp += (v - lp) * c;
          lp2 += (lp - lp2) * c;
          v = lp2;
        }
        x[i] = v * e;
      }
    });
  }
  /* Arma por adelantado los sonidos de la canción, a ratitos, para que nada se trabe al bailar */
  async prepara(cual) {
    this.cual = cual;
    const C = this.C, T = [];
    for (const p of ["bombo", "tarola", "tambor", "contratiempo", "platillo", "maraca"]) T.push(() => this.golpe(p));
    for (const M of [C.A, C.B]) for (const co of M) for (const [, n, l] of co) T.push(() => this.onda(C.voz, n, l));
    for (const a of new Set([...C.acA, ...C.acB])) {
      for (const n of this.escalera(ACO[a], 31, 4)) T.push(() => this.cuerda(n, "bajo"));
      for (const n of this.escalera(ACO[a], 55, 3)) T.push(() => this.cuerda(n, "guitarra"));
      T.push(() => this.colchon(a));
    }
    let t = performance.now();
    for (const f of T) {
      f();
      if (performance.now() - t > 10) {
        await new Promise((r) => setTimeout(r));
        t = performance.now();
      }
    }
  }
  colchon(a) {
    return this.buf("col" + a + this.cual, this.neg * 4 + 0.3, (x, N, sr) => {
      const L = this.escalera(ACO[a], 57, 3);
      for (const n of L) for (const d of [0.998, 1.003]) for (let h = 1; h < 5; h++) {
        const w = (TAU * hz(n) * d * h) / sr, g = 0.16 / h ** 1.6;
        for (let i = 0; i < N; i++) x[i] += Math.sin(w * i + h) * g;
      }
      const fi = this.neg * 4 * sr;
      for (let i = 0; i < N; i++) x[i] *= Math.min(1, i / (sr * 0.12)) * (i > fi ? Math.max(0, 1 - (i - fi) / (0.3 * sr)) : 1);
    });
  }
  arranca(cual, en) {
    this.cual = cual;
    this.t0 = en;
    this.k = 0;
    this.activa = true;
    this.fila = [];
  }
  para() {
    this.activa = false;
    this.t0 = null;
    const g = this.sal.gain, t = this.A.currentTime;
    g.cancelScheduledValues(t);
    g.setTargetAtTime(0.0001, t, 0.06);
    setTimeout(() => { if (!this.activa) g.setTargetAtTime(0.68, this.A.currentTime, 0.01); }, 420);
  }
  tiempo() {
    return this.t0 == null ? 0 : (this.A.currentTime - Math.min(0.25, this.A.outputLatency || 0) - this.t0) / this.neg;
  }
  tic(hasta = this.A.currentTime + 0.16) {
    if (!this.activa) return;
    const d = this.neg / 4;
    while (this.t0 + this.k * d < hasta) {
      this.nota16(this.k, this.t0 + this.k * d);
      this.k++;
    }
  }
  nota16(k, c) {
    const C = this.C,
      i = k % 16,
      be = k / 4,
      n = Math.floor((be - ENTRA) / BLOQUE),
      tot = BAILES[this.cual].length,
      bus = this.sal,
      S = (b, f, p = 0, e = 0.3, t = 1) => this.suelta(b, f, p, c, bus, e, t);
    if (be < ENTRA) {
      if (k % 4 === 0) S(this.golpe("contratiempo"), be >= 4 ? 0.5 : 0.28, 0, 0.4, be >= 4 ? 0.5 : 0.7);
      if (be >= 4 && k % 4 === 0) S(this.golpe("tarola"), 0.16 + (be - 4) * 0.07, 0, 0.3);
      if (k === 0) S(this.colchon(C.acA[0]), 0.3, 0, 0.5);
      if (k === 16) S(this.colchon(C.acA[3]), 0.3, 0, 0.5);
      return;
    }
    if (n >= tot) {
      const z = k - (ENTRA + tot * BLOQUE) * 4;
      if (z === 0) {
        const a = ACO[C.acA[0]];
        S(this.golpe("bombo"), 0.95, 0, 0.2);
        S(this.golpe("platillo"), 0.4, 0.2, 0.6);
        S(this.colchon(C.acA[0]), 0.45, 0, 0.7);
        S(this.cuerda(this.escalera(a, 31, 1)[0], "bajo"), 0.8, 0, 0.2);
      }
      return;
    }
    const pa = PARTES[n],
      B = pa === "B",
      co = (n % 2) * 2 + Math.floor(((be - ENTRA) % BLOQUE) / 4),
      a = ACO[(B ? C.acB : C.acA)[co]],
      baja = pa === "calla",
      fin = n + 1 < tot && PARTES[n + 1] !== pa && co % 2 === 1 && i >= 12,
      pon = (s, g, f, p, e) => { if (+s[i]) S(this.golpe(g), (+s[i] / 9) * f, p, e, 0.98 + Math.random() * 0.04); };
    if (!baja || i === 0) pon(C.bombo, "bombo", 0.92, 0, 0.04);
    if (!baja) {
      pon(C.caja, "tarola", 0.52, 0.05, 0.35);
      pon(C.tambor, "tambor", 0.5, 0.25, 0.3);
    }
    pon(C.plato, "contratiempo", baja ? 0.16 : 0.24, -0.25, 0.1);
    pon(C.guiro, "maraca", 0.3, 0.45, 0.15);
    if (fin) S(this.golpe("tambor"), 0.34 + (i - 12) * 0.09, 0.3 - (i - 12) * 0.2, 0.3, 1.25 - (i - 12) * 0.1);
    if (k % 64 === 32 && n && PARTES[n - 1] !== pa) S(this.golpe("platillo"), 0.3, -0.2, 0.5);
    for (const [q, g] of C.bajo) if (q === i && (!baja || q === 0)) S(this.cuerda(this.escalera(a, 31, 4)[g], "bajo"), 0.8, 0, 0.05);
    if (C.rasgo.includes(i) && !baja) this.escalera(a, 55, 3).forEach((m, q) => this.suelta(this.cuerda(m, "guitarra"), 0.15, -0.4, c + q * 0.01, bus, 0.3));
    if (i === 0) S(this.colchon((B ? C.acB : C.acA)[co]), B || baja ? 0.26 : 0.17, 0, 0.5);
    if (pa !== "sin") for (const [q, m, l] of (B ? C.B : C.A)[co]) if (q === i) {
      S(this.onda(C.voz, m, l), baja ? 0.2 : 0.31, 0.12, 0.45);
      this.fila.push({ t: c, m });
    }
    if (this.fila.length > 60) this.fila.splice(0, 30);
  }
  tin(nivel, x) {
    const n = [0, 72, 76, 81][nivel];
    if (n) this.suelta(this.piano(n), 0.2, x * 1.2 - 0.6, 0, this.sal, 0.7);
  }
}
