/* Cuerpo por cámara, parte que no necesita cámara: suaviza, rellena huecos y reconoce movimientos. Reutilizable en cualquier juego.
   Puntos de MediaPipe Pose (33). Todo sale EN ESPEJO: lo que haces a tu izquierda se ve a la izquierda.
   P[i] = {x,y,v} en pantalla 0..1 · M[i] = [x, y, z] en metros: x a la derecha de la pantalla, y hacia el fondo, z hacia arriba, desde la cadera. */
export const PT = {
  nariz: 0,
  ojoI: 2,
  ojoD: 5,
  orejaI: 7,
  orejaD: 8,
  hI: 11,
  hD: 12,
  cI: 13,
  cD: 14,
  mI: 15,
  mD: 16,
  iI: 19,
  iD: 20,
  caI: 23,
  caD: 24,
  rI: 25,
  rD: 26,
  tI: 27,
  tD: 28,
  pI: 31,
  pD: 32
};
/* Filtro «un euro»: quieto = firme, rápido = sin retraso. */
class Euro {
  constructor(min, beta) {
    this.min = min;
    this.beta = beta;
    this.x = null;
    this.d = 0;
  }
  paso(v, dt) {
    if (this.x === null) {
      this.x = v;
      return v;
    }
    const a = (f) => 1 / (1 + 1 / (2 * Math.PI * f * dt)), d = (v - this.x) / dt;
    this.d += (d - this.d) * a(1.2);
    return (this.x += (v - this.x) * a(this.min + this.beta * Math.abs(this.d)));
  }
}
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]),
  med = (a, b) => a.map((v, i) => (v + b[i]) / 2);
export class Cuerpo {
  constructor() {
    this.F = null;
    this.falta = 9;
    this.hay = false;
    this.v = new Array(33).fill(0);
    this.P = null;
    this.M = null;
  }
  /* L = puntos en la imagen, W = puntos en metros, asp = ancho/alto. Con L nulo cuenta como cuadro perdido. */
  paso(L, W, dt, asp = 16 / 9) {
    if (!L) {
      this.falta += dt;
      if (this.falta > 0.4) {
        this.hay = false;
        this.F = null;
      }
      return this;
    }
    if (!this.F || this.falta > 0.4) {
      this.F = L.map(() => [new Euro(1.6, 9), new Euro(1.6, 9), new Euro(1.5, 1.6), new Euro(1.0, 0.7), new Euro(1.5, 1.6)]);
      this.P = L.map(() => ({ x: 0, y: 0, v: 0 }));
      this.M = L.map(() => [0, 0, 0]);
      this.v.fill(0.5);
    }
    this.falta = 0;
    this.hay = true;
    this.asp = asp;
    L.forEach((p, i) => {
      const f = this.F[i],
        w = W[i],
        dentro = p.x > -0.03 && p.x < 1.03 && p.y > -0.03 && p.y < 1.05,
        vis = (p.visibility ?? 1) * (dentro ? 1 : 0.25);
      this.v[i] += (vis - this.v[i]) * (1 - Math.exp(-dt * 14));
      const q = this.P[i], firme = vis > 0.3 || q.v === 0;
      if (firme) {
        q.x = f[0].paso(1 - p.x, dt);
        q.y = f[1].paso(p.y, dt);
        this.M[i] = [f[2].paso(-w.x, dt), f[3].paso(w.z, dt), f[4].paso(-w.y, dt)];
      }
      q.v = this.v[i];
    });
    return this;
  }
  ve(...n) { return this.hay && n.every((k) => this.v[PT[k]] > 0.5); }
  get torso() { return this.ve("hI", "hD"); }
  get piernas() {
    return this.ve("caI", "caD", "rI", "rD") && (this.v[PT.tI] > 0.4 || this.v[PT.tD] > 0.4);
  }
  brazo(l) {
    return this.hay && this.v[PT["h" + l]] > 0.45 && this.v[PT["c" + l]] > 0.4 && this.v[PT["m" + l]] > 0.35;
  }
}
/* Movimientos de pelea y baile. Se calibra solo con tu postura de reposo. */
export class Gestos {
  constructor() {
    this.n = null;
    this.cal = 0;
    this.t = 0;
    this.b = { I: this.nuevo(), D: this.nuevo() };
    this.est = { guardia: false, agacha: false, salta: false, lado: 0, arriba: false };
    this.pie = { I: 0, D: 0 };
  }
  nuevo() { return { ult: null, vel: 0, dobla: 9, seco: 0, ext: 0, vx: 0, arr: 0 }; }
  recalibra() {
    this.n = null;
    this.cal = 0;
    this.tc = 0;
  }
  get listo() { return this.cal >= 0.7; }
  /* Devuelve sucesos de este cuadro: {tipo:"puno", lado, alto} · {tipo:"patada", lado} · {tipo:"salto"} */
  paso(c, dt) {
    this.t += dt;
    const E = [], e = this.est;
    if (!c.torso) {
      if (!c.hay) Object.assign(e, { guardia: false, agacha: false, salta: false, lado: 0, arriba: false });
      return E;
    }
    const P = c.P,
      M = c.M,
      A = c.asp,
      sx = ((P[11].x + P[12].x) / 2) * A,
      sy = (P[11].y + P[12].y) / 2,
      an = Math.max(0.03, Math.hypot((P[11].x - P[12].x) * A, P[11].y - P[12].y)),
      nx = P[0].x * A,
      ny = P[0].y;
    this.an = this.an ? this.an + (Math.max(an, this.an * 0.6) - this.an) * Math.min(1, dt * 1.5) : an;
    const U = this.an;
    if (this.cal < 0.7) {
      this.tc = (this.tc || 0) + dt;
      if (this.tc > 2.5 && this.n) {
        this.cal = 1;
        return E;
      }
      const q = this.n && Math.hypot(sx - this.n.x, sy - this.n.y) < U * 0.35;
      if (!q) {
        this.n = { x: sx, y: sy };
        this.cal = 0;
      } else {
        this.cal += dt;
        const k = Math.min(1, dt * 5);
        this.n.x += (sx - this.n.x) * k;
        this.n.y += (sy - this.n.y) * k;
      }
      return E;
    }
    const dx = (sx - this.n.x) / U, dy = (sy - this.n.y) / U;
    this.vy = this.vy === undefined ? 0 : this.vy + ((dy - this.ady) / dt - this.vy) * Math.min(1, dt * 18);
    this.ady = dy;
    // postura, con margen de entrada y de salida para que no parpadee
    const h = (on, v, a, b) => (on ? v > b : v > a);
    e.agacha = h(e.agacha, dy, 0.42, 0.26);
    const inc = dx + ((nx - sx) / U) * 0.35, l = Math.abs(inc) > (e.lado ? 0.24 : 0.38) ? Math.sign(inc) : 0;
    e.lado = l;
    e.fuerzaLado = inc;
    const sal = dy < -0.2 && this.vy < -0.7;
    if (sal && !e.salta) {
      e.salta = true;
      this.ts = this.t;
      E.push({ tipo: "salto" });
    }
    if (e.salta && (dy > -0.1 || this.t - this.ts > 0.9)) e.salta = false;
    if (Math.abs(dx) < 0.3 && Math.abs(dy) < 0.2) {
      this.n.x += (sx - this.n.x) * dt * 0.25;
      this.n.y += (sy - this.n.y) * dt * 0.25;
    } else {
      this.n.x += (sx - this.n.x) * dt * 0.05;
      this.n.y += (sy - this.n.y) * dt * 0.05;
    }
    let g = 0, arr = 0;
    for (const q of ["I", "D"]) {
      const b = this.b[q],
        H = M[PT["h" + q]],
        C = M[PT["c" + q]],
        K = M[PT["m" + q]],
        pm = P[PT["m" + q]],
        ph = P[PT["h" + q]];
      b.seco = Math.max(0, b.seco - dt);
      if (!c.brazo(q)) {
        b.ult = null;
        continue;
      }
      const largo = dist(H, C) + dist(C, K),
        ext = dist(H, K) / largo,
        r = [K[0] - H[0], K[1] - H[1], K[2] - H[2]],
        vel = b.ult ? Math.hypot(...r.map((v, i) => v - b.ult[i])) / dt / largo : 0,
        vx = b.ult ? (ext - b.ext) / dt : 0;
      b.vel += (vel - b.vel) * Math.min(1, dt * 22);
      b.vx += (vx - b.vx) * Math.min(1, dt * 22);
      b.ext = ext;
      b.ult = r;
      if (ext < 0.74) b.dobla = this.t;
      // golpe: venía doblado y se estira rápido hacia enfrente, un lado o arriba (no al bajar la mano)
      const baja = r[2] < -0.62 * largo;
      if (!b.seco && this.t - b.dobla < 0.42 && ext > 0.8 && b.vel > 1.75 && b.vx > 0.65 && !baja) {
        b.seco = 0.24;
        b.dobla = -9;
        E.push({ tipo: "puno", lado: q, alto: r[2] > 0.5 * largo });
      }
      const cx = (pm.x * A - nx) / U, cy = (pm.y - ny) / U;
      if (Math.abs(cx) < 0.75 && cy > -0.6 && cy < 0.95 && ext < 0.8 && b.vel < 2.4) g++;
      if (pm.y < ny - U * 0.35 && ext > 0.6) arr++;
      const tb = M[PT["t" + q]], ro = M[PT["r" + (q === "I" ? "D" : "I")]];
      this.pie[q] = Math.max(0, this.pie[q] - dt);
      if (c.piernas && c.v[PT["t" + q]] > 0.5 && !this.pie[q] && !e.salta && tb[2] > ro[2] - 0.08) {
        this.pie[q] = 0.7;
        E.push({ tipo: "patada", lado: q });
      }
    }
    this.tg = g === 2 ? Math.min(0.2, (this.tg || 0) + dt) : Math.max(0, (this.tg || 0) - dt * 1.6);
    e.guardia = e.guardia ? this.tg > 0.02 : this.tg > 0.09;
    e.arriba = arr === 2;
    return E;
  }
}
