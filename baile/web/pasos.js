/* Los pasos de baile, como poses clave que caen justo en el tiempo. Sin dibujo ni cámara.
   Brazo = [A, D, B, E]: A = ángulo del brazo desde abajo hacia afuera (90 = a un lado, 180 = arriba), D = cuánto va al frente; B y E, lo mismo del antebrazo.
   Pierna = igual: muslo y espinilla. x = paso de lado (m), le = inclinación, gi = giro, br = brinco (m). i = lado izquierdo de la pantalla. */
const R = { i: [14, 0.1, 9, 0.22], d: [14, 0.1, 9, 0.22], pi: [5, 0, 3, 0], pd: [5, 0, 3, 0], x: 0, le: 0, gi: 0, br: 0 };
const ve = (k) => ({ i: k.d, d: k.i, pi: k.pd, pd: k.pi, x: -(k.x || 0), le: -(k.le || 0), gi: -(k.gi || 0), br: k.br });   // la misma pose, al otro lado
const par = (a) => {
  const q = ve(a);
  for (const n in q) if (q[n] === undefined) delete q[n];
  return q;
},
  dos = (a) => [[0, a], [2, par(a)]],
  cadera = [42, -0.1, -58, 0.25];
const aplA = { x: -0.17, i: [62, 0.15, 86, 0.25], d: [62, 0.15, 86, 0.25], pi: [16, 0, 8, 0] },
  aplB = { x: -0.1, i: [152, 0.2, 200, 0.2], d: [152, 0.2, 200, 0.2], br: 0.02 };
const cum = { x: -0.13, le: 5, gi: 13, i: [30, -0.15, 62, 0.72], d: [16, 0.3, -38, 0.74], pi: [9, 0.16, 4, -0.2], pd: [7, -0.28, 5, -0.5] };
const disA = { x: 0.1, le: -9, d: [136, 0.05, 138, 0.05], i: cadera, pd: [13, 0, 6, 0] },
  disB = { x: -0.03, le: 7, d: [22, 0.3, -66, 0.35], i: cadera, pi: [10, 0.1, 5, -0.12] };
const bra = { x: 0, pi: [13, 0.1, 7, -0.1], pd: [13, 0.1, 7, -0.1] },
  lazo = (B, E, x) => ({ x, le: x * 40, i: cadera, d: [138, 0.1, B, E], pi: [10, 0.12, 5, -0.14], pd: [10, 0.12, 5, -0.14] });
export const PASOS = {
  cumbia: { n: "Cumbia", p: 4, k: dos(cum) },
  aplaude: { n: "Palmas arriba", p: 4, k: [[0, aplA], [1, aplB], [2, par(aplA)], [3, par(aplB)]] },
  ola: { n: "La ola", p: 4, k: dos({ x: -0.14, le: -13, i: [122, 0.05, 138, 0.05], d: [176, 0.05, 205, 0.05], pi: [12, 0.05, 5, -0.06] }) },
  disco: { n: "Apunta al cielo", p: 8, k: [[0, disA], [1, disB], [2, disA], [3, disB], [4, par(disA)], [5, par(disB)], [6, par(disA)], [7, par(disB)]] },
  abre: { n: "Abre y cierra", p: 4, k: [[0, { ...bra, i: [92, 0, 92, 0], d: [92, 0, 92, 0] }], [1, { i: [78, 0.25, -82, 0.35], d: [78, 0.25, -82, 0.35] }], [2, { ...bra, i: [142, 0, 146, 0], d: [142, 0, 146, 0] }], [3, { i: [78, 0.25, -82, 0.35], d: [78, 0.25, -82, 0.35] }]] },
  rodilla: { n: "Rodilla arriba", p: 4, k: [[0, { x: 0.05, pi: [14, 0.82, 2, -0.12], i: [46, 0.2, 118, 0.35], d: [46, 0.2, 118, 0.35] }], [1, { i: [150, 0.05, 168, 0.05], d: [150, 0.05, 168, 0.05] }], [2, { x: -0.05, pd: [14, 0.82, 2, -0.12], i: [46, 0.2, 118, 0.35], d: [46, 0.2, 118, 0.35] }], [3, { i: [150, 0.05, 168, 0.05], d: [150, 0.05, 168, 0.05] }]] },
  robot: { n: "El robot", p: 4, k: dos({ gi: 8, i: [90, 0, 180, 0.05], d: [90, 0, 2, 0.05], pi: [9, 0.1, 4, -0.12] }) },
  punos: {
    n: "Puño al cielo", p: 4, k: [0, 1, 2, 3].map((q) => {
      const a = { x: -0.06, le: -6, i: [166, 0.05, 176, 0.05], d: [64, 0.1, 150, 0.3], pi: [10, 0.14, 5, -0.18] };
      return [q, q % 2 ? par(a) : a];
    })
  },
  ventana: {
    n: "Limpiavidrios", p: 4, k: [0, 1, 2, 3].map((q) => {
      const a = { x: -0.09, le: -3, i: [88, 0.1, 138, 0.1], d: [88, 0.1, 218, 0.1], pi: [11, 0.08, 5, -0.1] };
      return [q, q % 2 ? par(a) : a];
    })
  },
  brinca: { n: "¡Brinca!", p: 4, k: [0, 1, 2, 3].map((q) => [q, q % 2 ? { br: 0.2, i: [156, 0, 170, 0], d: [156, 0, 170, 0], pi: [9, 0, 7, 0], pd: [9, 0, 7, 0] } : { i: [34, 0.1, 92, 0.3], d: [34, 0.1, 92, 0.3], pi: [13, 0.42, 7, -0.36], pd: [13, 0.42, 7, -0.36] }]) },
  lazo: { n: "El lazo", p: 4, k: [[0, lazo(140, 0.1, -0.09)], [1, lazo(176, 0.35, 0)], [2, lazo(214, 0.1, 0.09)], [3, lazo(176, -0.25, 0)]] },
  espera: { n: "Prepárate", p: 2, k: [[0, { x: -0.05, pi: [7, 0.08, 4, -0.1] }], [1, { x: 0.05, pd: [7, 0.08, 4, -0.1] }]] },
  final: { n: "Pose final", p: 99, k: [[0, { le: -8, x: 0.06, d: [140, 0.05, 142, 0.05], i: cadera, pd: [15, 0, 7, 0] }]] },
};
/* Cada canción: lista de pasos, 8 tiempos cada uno */
export const BAILES = {
  cumbia: ["cumbia", "cumbia", "aplaude", "cumbia", "lazo", "ola", "disco", "cumbia", "rodilla", "lazo", "aplaude", "ola", "cumbia", "brinca"],
  neon: ["robot", "disco", "abre", "ventana", "disco", "punos", "robot", "aplaude", "abre", "disco", "ventana", "punos", "brinca", "ola"],
  salta: ["aplaude", "punos", "brinca", "abre", "rodilla", "ola", "punos", "brinca", "ventana", "rodilla", "aplaude", "disco", "brinca", "punos"],
};
export const ENTRA = 8, BLOQUE = 8, largo = (b) => ENTRA + BAILES[b].length * BLOQUE + 8;
const mz = (a, b, f) => a + (b - a) * f,
  mezcla = (a, b, f) => {
    const q = {};
    for (const n in R) {
      const x = a[n] ?? R[n], y = b[n] ?? R[n];
      q[n] = Array.isArray(x) ? x.map((v, i) => mz(v, y[i], f)) : mz(x, y, f);
    }
    return q;
  };
const suave = (f) => {
  f = Math.max(0, Math.min(1, (f - 0.12) / 0.88));
  return f * f * f * (f * (f * 6 - 15) + 10);
};
/* Pose del paso en el tiempo b (en tiempos de música, desde que empezó el paso). Llega a cada pose clave justo en su tiempo. */
export function pose(id, b) {
  const P = PASOS[id], K = P.k;
  b = Math.max(0, b);
  const c = b % P.p;
  let i = K.length - 1;
  while (i > 0 && K[i][0] > c) i--;
  const a = K[i],
    s = K[(i + 1) % K.length],
    fin = i + 1 < K.length ? s[0] : P.p,
    f = suave((c - a[0]) / (fin - a[0])),
    q = mezcla(a[1], s[1], K.length > 1 ? f : 0);
  q.re = 0.5 - 0.5 * Math.cos(c * 2 * Math.PI);
  return q;   // rebote suave en cada tiempo
}
export const claves = (id) => PASOS[id].k.map((k) => k[0]),
  objetivo = (id, c) => mezcla(PASOS[id].k.find((k) => k[0] === c)[1], R, 0);
/* En qué va el baile en el tiempo b: paso actual, su tiempo interno, y el que sigue */
export function donde(baile, b) {
  const L = BAILES[baile], n = Math.floor((b - ENTRA) / BLOQUE);
  if (b < ENTRA) return { id: "espera", b: Math.max(0, b), n: -1, sigue: L[0], falta: ENTRA - b };
  if (n >= L.length) return { id: "final", b: b - ENTRA - L.length * BLOQUE, n: L.length, sigue: null, falta: 99 };
  return { id: L[n], b: b - ENTRA - n * BLOQUE, n, sigue: L[n + 1] || "final", falta: ENTRA + (n + 1) * BLOQUE - b };
}
/* Pose mezclada al cambiar de paso, para que no haya saltos */
export function ahora(baile, b) {
  const q = donde(baile, b);
  let p = pose(q.id, q.b);
  if (q.falta < 0.88) p = mezcla(p, pose(q.sigue, 0), suave(1 - q.falta)), (p.re = 0.5 - 0.5 * Math.cos(b * 2 * Math.PI));
  return p;
}

/* ---------- de pose a cuerpo: 33 puntos en metros, [x derecha, y fondo, z arriba] desde el piso ---------- */
const G = Math.PI / 180,
  dir = (a, d, s) => {
    const c = Math.sqrt(Math.max(0, 1 - d * d));
    return [s * Math.sin(a * G) * c, -d, -Math.cos(a * G) * c];
  },
  su = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const LARGO = { hombro: 0.19, cadera: 0.11, torso: 0.5, brazo: 0.29, ante: 0.26, muslo: 0.42, espi: 0.42, mano: 0.09 };
export function cuerpo(q) {
  const M = Array.from({ length: 33 }, () => [0, 0, 0]),
    L = LARGO,
    le = q.le * G,
    gi = q.gi * G,
    ca = [[11, 13, 15, 19, 17, 23, 25, 27, 31, -1, q.i, q.pi], [12, 14, 16, 20, 18, 24, 26, 28, 32, 1, q.d, q.pd]];
  let bajo = 9;
  for (const [h, c, m, i1, i2, cd, r, t, p, s, b, g] of ca) {
    M[cd] = [s * L.cadera, 0, 0];
    M[r] = su(M[cd], dir(g[0], g[1], s), L.muslo);
    M[t] = su(M[r], dir(g[2], g[3], s), L.espi);
    M[p] = su(M[t], [s * 0.03, -0.12, -0.05]);
    bajo = Math.min(bajo, M[t][2]);
    M[h] = [Math.sin(le) * L.torso + s * L.hombro * Math.cos(gi) * Math.cos(le), s * L.hombro * Math.sin(gi), Math.cos(le) * L.torso - s * L.hombro * Math.sin(le)];
    M[c] = su(M[h], dir(b[0], b[1], s), L.brazo);
    M[m] = su(M[c], dir(b[2], b[3], s), L.ante);
    M[i1] = su(M[m], dir(b[2], b[3], s), L.mano);
    M[i2] = M[i1];
  }
  const ce = [Math.sin(le * 0.7) * (L.torso + 0.24), -0.03, L.torso + 0.24];
  M[0] = su(ce, [Math.sin(gi * 0.5) * 0.06, -0.1, 0]);
  for (const i of [1, 2, 3, 4, 5, 6, 9, 10]) M[i] = M[0];
  M[7] = su(ce, [-0.085, 0, 0.01]);
  M[8] = su(ce, [0.085, 0, 0.01]);
  const z = -bajo + 0.07 + q.br - q.re * 0.022 * (q.br < 0.03 ? 1 : 0);
  for (let i = 0; i < 33; i++) { M[i] = [M[i][0] + q.x, M[i][1], M[i][2] + z]; }
  for (const i of [29, 30]) M[i] = M[i - 2];
  return M;
}
/* ---------- calificar ---------- */
const TR = [[11, 13, 1], [13, 15, 1.25], [12, 14, 1], [14, 16, 1.25], [23, 25, 0.55], [24, 26, 0.55]],
  TAM = { 1: LARGO.brazo, 1.25: LARGO.ante, 0.55: LARGO.muslo };
/* P = puntos de la persona en pantalla (x derecha, y abajo, ya en espejo, misma escala en ambos); M = cuerpo de la pose clave. 0 a 1. */
export function parecido(P, M) {
  let s = 0, w = 0;
  for (const [a, b, pe] of TR) {
    if ((P[a].v ?? 1) < 0.4 || (P[b].v ?? 1) < 0.4) continue;
    const tx = M[b][0] - M[a][0],
      ty = -(M[b][2] - M[a][2]),
      x = P[b].x - P[a].x,
      y = P[b].y - P[a].y,
      lt = Math.hypot(tx, ty),
      lp = Math.hypot(x, y);
    if (lp < 1e-6) continue;
    const k = pe * Math.min(1, (lt / TAM[pe]) ** 2 + 0.05),
      an = Math.acos(Math.max(-1, Math.min(1, (tx * x + ty * y) / (lt * lp || 1)))) / G;
    s += k * Math.max(0, 1 - Math.max(0, an - 18) / 46);
    w += k;
  }
  return w > 0.6 ? s / w : -1;
}
export class Juez {
  constructor() {
    this.h = [];
    this.hechos = new Set();
    this.puntos = 0;
    this.max = 0;
    this.racha = 0;
    this.mejor = 0;
    this.cuenta = [0, 0, 0, 0];
  }
  ve(b, P) {
    const u = Math.hypot(P[11].x - P[12].x, P[11].y - P[12].y) || 1e-6,
      cx = (P[11].x + P[12].x) / 2,
      cy = (P[11].y + P[12].y) / 2;
    this.h.push({ b, P: P.map((p) => ({ x: p.x, y: p.y, v: p.v })), n: [15, 16].flatMap((i) => [(P[i].x - cx) / u, (P[i].y - cy) / u]), u });
    while (this.h.length && this.h[0].b < b - 4.5) this.h.shift();
  }
  /* Califica las poses clave que ya pasaron. Devuelve [{b, s, nivel}] */
  paso(baile, b) {
    const E = [];
    for (let t = Math.max(ENTRA, Math.ceil(b - 3)); t <= b - 0.62; t++) {
      if (this.hechos.has(t)) continue;
      const q = donde(baile, t + 0.001);
      if (q.id === "espera" || q.id === "final") continue;
      const c = Math.round(q.b) % PASOS[q.id].p;
      if (!claves(q.id).includes(c)) continue;
      this.hechos.add(t);
      this.max += 100;
      const M = cuerpo({ ...objetivo(q.id, c), re: 0 }), V = this.h.filter((h) => h.b > t - 0.28 && h.b < t + 0.5);
      let s = -1;
      for (const h of V) s = Math.max(s, parecido(h.P, M));
      if (s < 0) {
        E.push({ b: t, s: 0, nivel: 0, sin: true });
        this.racha = 0;
        this.cuenta[0]++;
        continue;
      }
      const Z = this.h.filter((h) => h.b > t - 2.3 && h.b < t + 0.62);
      let mu = 0;
      for (let k = 0; k < 4; k++) {
        const v = Z.map((h) => h.n[k]);
        mu += Math.max(...v) - Math.min(...v);
      }
      s *= Math.min(1, 0.25 + mu / 1.5);
      const nivel = s > 0.83 ? 3 : s > 0.64 ? 2 : s > 0.42 ? 1 : 0;
      this.racha = nivel ? this.racha + 1 : 0;
      this.mejor = Math.max(this.mejor, this.racha);
      this.cuenta[nivel]++;
      this.puntos += Math.round(nivel === 3 ? 100 : nivel === 2 ? 75 : nivel === 1 ? 45 : 0);
      E.push({ b: t, s, nivel });
    }
    return E;
  }
  get parte() { return this.max ? this.puntos / this.max : 0; }
  get estrellas() {
    const p = this.parte;
    return p > 0.86 ? 5 : p > 0.7 ? 4 : p > 0.52 ? 3 : p > 0.32 ? 2 : p > 0.1 ? 1 : 0;
  }
}
