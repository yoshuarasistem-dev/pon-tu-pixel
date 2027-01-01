/* Pasa tu cuerpo completo a Lupe: tronco, cabeza, codos, manos, rodillas, agacharse y saltar. */
import { V, G } from "./figura3d.js";
import { PT } from "./gestos.js";
const lim = (x, a, b) => Math.max(a, Math.min(b, x)),
  MANO = { izq: [-0.64, -0.12, 1.4], der: [0.7, -0.21, 1.58] },
  LADO = { izq: "I", der: "D" },
  S = { izq: -1, der: 1 };
const REPOSO = { izq: { u: [-0.45, -0.1, -0.88], f: [-0.2, -0.45, -0.87] }, der: { u: [0.45, -0.1, -0.88], f: [0.2, -0.45, -0.87] } };
export class Imita {
  constructor(op = {}) {
    this.op = op;
    this.s = {};
    this.base = null;
    this.salto = 0;
    this.faldon = 0;
    this.vf = 0;
    this.ax = 0;
  }
  va(n, v, dt, r) {
    const a = this.s[n], k = 1 - Math.exp(-dt * r);
    return (this.s[n] = a === undefined ? v : Array.isArray(v) ? V.m(a, v, k) : a + (v - a) * k);
  }
  pon(L, k, dt, pulso = 0) {
    const M = k.M, c = k, m2 = (a, b) => V.m(M[a], M[b], 0.5);
    let lean = 0, fr = 0, gira = 0, cx = 0, cy = 0;
    if (c.torso) {
      const h = m2(11, 12), ej = V.r(M[12], M[11]);
      gira = lim((Math.atan2(ej[1], ej[0]) * 180) / Math.PI, -65, 65);
      const ca = c.ve("caI", "caD") ? m2(23, 24) : V.s(h, [0, 0, -0.5]), t = V.r(h, ca);
      lean = lim((Math.atan2(t[0], t[2]) * 180) / Math.PI, -40, 40);
      fr = lim((Math.atan2(-t[1], t[2]) * 180) / Math.PI - 4, -14, 32);
      const oI = k.P[7], oD = k.P[8], nz = k.P[0], an = Math.max(0.01, Math.abs(oD.x - oI.x));
      cx = lim((Math.atan2(oD.y - oI.y, an * c.asp) * 180) / Math.PI, -28, 28);
      cy = lim(((nz.x - (oI.x + oD.x) / 2) / an) * 55, -40, 40);
    }
    lean = this.va("lean", lean, dt, 16);
    fr = this.va("fr", fr, dt, 10);
    gira = this.va("gira", gira, dt, 12);
    cx = this.va("cx", cx, dt, 14);
    cy = this.va("cy", cy, dt, 14);
    // dónde estás parado, agacharte y saltar: comparado con tu altura normal
    let x = 0, baja = 0, sube = 0;
    if (c.torso) {
      const P = c.P,
        sy = (P[11].y + P[12].y) / 2,
        sx = (P[11].x + P[12].x) / 2,
        U = Math.max(0.03, Math.hypot((P[11].x - P[12].x) * c.asp, P[11].y - P[12].y));
      this.U = this.U ? this.U + (Math.max(U, this.U * 0.65) - this.U) * Math.min(1, dt) : U;
      if (this.base === null) this.base = sy;
      const d = (sy - this.base) / this.U;
      this.base += (sy - this.base) * dt * (Math.abs(d) < 0.18 ? 0.6 : 0.06);
      x = lim((sx - 0.5) * 3.4, -1.5, 1.5);
      baja = lim((d - 0.12) * 0.42, 0, 0.42);
      sube = lim((-d - 0.14) * 1.0, 0, 0.9);
    }
    x = this.va("x", x, dt, 9);
    baja = this.va("baja", baja, dt, 13);
    if (this.op.sinSalto) sube = 0;
    sube = this.va("sube", sube, dt, 18);
    const vx = (x - this.ax) / Math.max(dt, 0.004);
    this.ax = x;
    this.vf += ((-(vx * 7 + lean * 0.2) - this.faldon) * 90 - this.vf * 9) * dt;
    this.faldon = lim(this.faldon + this.vf * dt, -16, 16);
    L.giros = {};
    L.mueve = {};
    L.pos = [x, 0, 0];
    const q = -lean;
    L.giros.cadera = G.xyz(0, lean * 0.3, gira * 0.45);
    L.giros.torso = G.xyz(fr * 0.6, lean * 0.45, gira * 0.35);
    L.giros.pecho = G.xyz(fr * 0.35, lean * 0.25, gira * 0.2);
    L.giros.cabeza_monitor = G.xyz(-fr * 0.5, cx - lean * 0.6, cy * 0.8 - gira * 0.4);
    L.giros.faldon = G.xyz(0, this.faldon, 0);
    // piernas: tus rodillas si se ven; si no, los pies quedan plantados
    const ve = c.piernas;
    let bajo = 0;
    L.mueve.cadera = [0, 0, 0];
    L.resuelve();
    if (ve) {
      let mz = 9;
      for (const l of ["izq", "der"]) {
        const e = LADO[l],
          ca = M[PT["ca" + e]],
          ro = M[PT["r" + e]],
          to = M[PT["t" + e]],
          u = this.va("pu" + l, this.dir(V.r(ro, ca), 1.1), dt, 16),
          f = this.va("pf" + l, this.dir(V.r(to, ro), 1.1), dt, 16);
        L.apunta("pierna_" + l, L.H[L.id["espinilla_" + l]].h, u);
        L.apunta("espinilla_" + l, L.H[L.id["pie_" + l]].h, f);
        L.uno(L.id["pie_" + l]);
        mz = Math.min(mz, L.punto("pie_" + l)[2]);
      }
      bajo = mz - 0.12;
    }
    const dz = ve ? this.va("dz", -bajo, dt, 22) : this.va("dz", -baja - 0.03 * pulso, dt, 22);
    L.mueve.cadera = [0, 0, dz + sube];
    L.resuelve();
    for (const l of ["izq", "der"]) {
      if (ve) {
        L.uno(L.id["pie_" + l]);
        L.derecho("pie_" + l);
      } else {
        const t = L.H[L.id["pie_" + l]].h;
        L.alcanza("pierna_" + l, "espinilla_" + l, t, [t[0] * 1.15, 0, t[2] + sube], [S[l] * 0.2, -1, 0]);
        L.uno(L.id["pie_" + l]);
        L.derecho("pie_" + l);
      }
    }
    for (const l of ["izq", "der"]) {
      const e = LADO[l], entero = c.brazo(e), suelta = entero ? null : this.suelta(c, e), hay = entero || !!suelta;
      let u = REPOSO[l].u, f = REPOSO[l].f;
      if (entero) {
        u = this.dir(V.r(M[PT["c" + e]], M[PT["h" + e]]), 0.85);
        f = this.dir(V.r(M[PT["m" + e]], M[PT["c" + e]]), 0.85);
      }
      if (suelta) {
        u = V.n([suelta[0] * 0.8 + S[l] * 0.35, -0.25, suelta[2] * 0.75 - 0.35]);
        f = V.n([suelta[0] - u[0] * 0.5, -0.4, suelta[2] - u[2] * 0.5]);
      }
      const r = entero ? 34 : hay ? 16 : 6;
      u = V.n(this.va("u" + l, u, dt, r));
      f = V.n(this.va("f" + l, f, dt, r));
      const cl = "clavicula_" + l;
      L.giros[cl] = G.xyz(0, -S[l] * lim(u[2] * 12, -3, 13), 0);
      L.uno(L.id[cl]);
      const b = "brazo_sup_" + l, a = "antebrazo_" + l;
      L.apunta(b, L.H[L.id[a]].h, u);
      L.apunta(a, MANO[l], f);
      // no atravesar el monitor ni la gabardina: se empuja la mano hacia afuera o al frente
      const C = L.punto("cabeza_monitor", [0, 0, 2.95]), p = L.punto(a, MANO[l]), d = V.r(p, C);
      let w = null;
      if (Math.abs(d[0]) < 0.66 && Math.abs(d[2]) < 0.62 && d[1] > -0.62) w = Math.abs(d[0]) > 0.4 ? [C[0] + S[l] * 0.7, p[1], p[2]] : [p[0], C[1] - 0.64, p[2]]; else if (p[2] < C[2] - 0.62 && Math.abs(p[0] - C[0]) < 0.36 && p[1] > C[1] - 0.44) w = [p[0], C[1] - 0.46, p[2]];
      if (w) L.alcanza(b, a, MANO[l], w, [S[l] * 0.9, 0.3, -0.7]);
      L.uno(L.id["mano_" + l]);
      if (l === "izq") { L.derecho("mano_izq"); }
    }
    return L.resuelve();
  }
  /* Sin codo a la vista: la mano suelta (o la muñeca) se compara con el hombro del mismo lado, en largos de brazo. */
  suelta(c, e) {
    if (!c.torso) return null;
    const h = c.P[PT["h" + e]],
      o = c.P[PT["h" + (e === "I" ? "D" : "I")]],
      U = Math.max(0.05, Math.hypot((h.x - o.x) * c.asp, h.y - o.y)) * 1.45;
    let m = c.v[PT["m" + e]] > 0.6 ? c.P[PT["m" + e]] : null;
    for (const q of c.manos || []) if (Math.abs(q.x - h.x) < Math.abs(q.x - o.x)) m = q;
    if (!m) return null;
    const x = lim(((m.x - h.x) * c.asp) / U, -1.1, 1.1), z = lim((h.y - m.y) / U, -1.1, 1.1);
    return [x, 0, z];
  }
  dir(v, ky) { return V.n([v[0], v[1] * ky, v[2]]); }
}
