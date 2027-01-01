/* De dos manos a un cuerpo entero: cómo se para, se inclina y se agacha Lupe. Sin dibujo ni cámara. */
import { V, G } from "./figura3d.js";
export const HOMBRO = { izq: [-0.4, 0, 2.3], der: [0.4, 0, 2.3] }, ALCANCE = 0.93;
const MANO = { izq: [-0.64, -0.12, 1.4], der: [0.7, -0.21, 1.58] },
  S = { izq: -1, der: 1 },
  lim = (x, a, b) => Math.max(a, Math.min(b, x));
/* mano en pantalla (0..1, ya en espejo) → punto frente a Lupe */
export function meta(l, x, y) {
  const h = HOMBRO[l], q = [(x - 0.5) * 3.1, -0.42, 2.42 + (0.46 - y) * 2.5];
  let d = V.r(q, h);
  const n = V.l(d);
  if (n > ALCANCE) d = V.k(d, ALCANCE / n);
  if (S[l] * (h[0] + d[0]) < -0.25) d[0] = S[l] * -0.25 - h[0];
  if (h[2] + d[2] > 2.45 && Math.abs(h[0] + d[0]) < 0.72) d[0] = S[l] * 0.72 - h[0];
  return V.s(h, d);
}   // sin cruzar los brazos ni atravesar el monitor
export const REPOSO = { izq: [-0.78, -0.28, 1.62], der: [0.8, -0.28, 1.62] };
/* reparte las manos vistas: con dos, la de la izquierda es la izquierda; con una, el lado donde está o el que ya tenía */
export function reparte(M, antes = {}) {
  if (M.length >= 2) {
    const o = [...M].sort((a, b) => a.x - b.x);
    return { izq: o[0], der: o[o.length - 1] };
  }
  if (!M.length) return {};
  const m = M[0];
  let l = m.x < 0.5 ? "izq" : "der";
  for (const k of ["izq", "der"]) if (antes[k] && antes[k].id === m.id && Math.abs(m.x - 0.5) < 0.18) l = k;
  return { [l]: m };
}
export class Cuerpo {
  constructor() {
    this.m = { izq: [...REPOSO.izq], der: [...REPOSO.der] };
    this.v = { izq: [0, 0, 0], der: [0, 0, 0] };
    this.lado = 0;
    this.baja = 0;
    this.cab = 0;
    this.faldon = 0;
    this.vl = 0;
  }
  paso(dt, metas, pulso, fase) {   // resorte: sigue rápido, con un poco de peso
    for (const l of ["izq", "der"]) {
      const q = metas[l] || REPOSO[l], k = metas[l] ? 260 : 60, c = 2 * Math.sqrt(k) * 0.82;
      for (let i = 0; i < 3; i++) {
        this.v[l][i] += ((q[i] - this.m[l][i]) * k - this.v[l][i] * c) * dt;
        this.m[l][i] += this.v[l][i] * dt;
      }
    }
    const a = this.m.izq,
      b = this.m.der,
      e = 1 - Math.exp(-dt * 8),
      activo = metas.izq || metas.der ? 1 : 0.45,
      x = lim((a[0] + b[0]) / 2, -0.5, 0.5) + Math.sin(fase * Math.PI) * 0.1 * activo,
      al = (a[2] + b[2]) / 2;
    const vx = (x - this.lado) * e;
    this.lado += vx;
    this.baja += (lim((1.95 - al) * 0.22, 0, 0.16) + 0.05 * pulso * activo + 0.015 - this.baja) * (1 - Math.exp(-dt * 14));
    this.cab += (lim((b[2] - a[2]) * 9, -11, 11) - this.cab) * e;
    this.vl += ((-(vx / Math.max(dt, 0.004)) * 9 - this.faldon) * 90 - this.vl * 9) * dt;
    this.faldon = lim(this.faldon + this.vl * dt, -13, 13);
  }
  pon(L) {
    const s = this.lado, al = (this.m.izq[2] + this.m.der[2]) / 2 - 1.9;
    L.giros = {};
    L.mueve = { cadera: [s * 0.36, 0, -this.baja] };
    L.giros.cadera = G.xyz(0, s * -4, s * -8);
    L.giros.torso = G.xyz(4 - al * 7, s * 13, (this.m.der[2] - this.m.izq[2]) * -7);
    L.giros.pecho = G.xyz(-al * 4, s * 6, 0);
    L.giros.cabeza_monitor = G.xyz(-al * 7, this.cab - s * 6, s * 14);
    L.giros.faldon = G.xyz(0, this.faldon, 0);
    L.resuelve();
    for (const l of ["izq", "der"]) {
      const q = S[l],
        R = L.R[L.id.pecho],
        c = V.r(L.punto("clavicula_" + l), [0, 0, 2.36]),
        m = V.s(this.m[l], V.k(c, 0.9)),
        sube = lim((m[2] - 2.35) * 14, -4, 14);
      L.giros["clavicula_" + l] = G.xyz(0, -q * sube, 0);
      L.uno(L.id["clavicula_" + l]);
      L.alcanza("brazo_sup_" + l, "antebrazo_" + l, MANO[l], m, [q * 0.9, 0.55, -0.75]);
      L.giros["mano_" + l] = mezcla(L, "mano_" + l, l === "izq" ? 0.85 : 0.25);
      const p = "pierna_" + l;
      L.alcanza(p, "espinilla_" + l, L.H[L.id["pie_" + l]].h, [q * 0.25, 0, 0.12], [q * 0.18, -1, 0]);
      L.uno(L.id["pie_" + l]);
      L.derecho("pie_" + l);
    }
    return L.resuelve();
  }
}
function mezcla(L, n, k) {
  const P = L.R[L.H[L.id[n]].p], T = G.T(P);
  if (k >= 1) return T;
  const tr = lim((T[0] + T[4] + T[8] - 1) / 2, -1, 1), a = (Math.acos(tr) * 180) / Math.PI;
  return a < 0.5 || a > 178 ? G.I : G.eje([T[7] - T[5], T[2] - T[6], T[3] - T[1]], a * k);
}
/* Luces al ritmo: aparecen a tiempo, se cierran y se tocan con la mano de Lupe. */
export class Luces {
  constructor(az = Math.random) {
    this.az = az;
    this.L = [];
    this.puntos = 0;
    this.racha = 0;
    this.mejor = 0;
    this.n = 0;
    this.ult = {};
  }
  nace(beat, nivel) {
    const dos = nivel > 1 && this.n % 6 === 5, k = dos ? ["izq", "der"] : [this.n % 2 ? "der" : "izq"];
    let g = this.az() * 125 - 45;
    for (const l of k) {
      if (!dos && this.ult[l] !== undefined && Math.abs(g - this.ult[l]) < 28) g = g > 20 ? g - 45 : g + 45;
      this.ult[l] = g;
      const a = (g * Math.PI) / 180, h = HOMBRO[l];
      let p = [h[0] + S[l] * Math.cos(a) * 0.86, -0.4, h[2] + Math.sin(a) * 0.86];
      if (p[2] > 2.45 && Math.abs(p[0]) < 0.82) p[0] = S[l] * 0.82;
      this.L.push({ l, p, beat, dado: false });
    }
    this.n++;
  }
  paso(beat, manos) {
    const E = [];
    for (const o of this.L) {
      if (o.dado) continue;
      const d = V.r(manos[o.l], o.p);
      if (beat > o.beat - 1.1 && Math.hypot(d[0] - (this.dx || 0), d[2]) < (this.rad || 0.24)) {
        o.dado = true;
        const j = Math.abs(beat - o.beat) < 0.35;
        this.racha++;
        this.mejor = Math.max(this.mejor, this.racha);
        const g = (j ? 100 : 50) * Math.min(4, 1 + Math.floor(this.racha / 8));
        this.puntos += g;
        E.push({ tipo: "toca", o, justo: j, g });
      } else if (beat > o.beat + 0.9) {
        o.dado = true;
        this.racha = 0;
        E.push({ tipo: "falla", o });
      }
    }
    this.L = this.L.filter((o) => !o.dado);
    return E;
  }
}
