/* Gente y público hechos de puntos. Viene de lupe-concierto/web/dibujo.js */
export const TAU = Math.PI * 2,
  lim = (v, a, b) => Math.max(a, Math.min(b, v)),
  azar = (n) => {
    let s = n;
    return () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
  };
const AR = Array.from({ length: 46 }, (_, i) => [Math.cos((i / 46) * TAU), Math.sin((i / 46) * TAU)]);
export const claro = (h, k) => {
  const n = parseInt(h.slice(1), 16), f = (v) => Math.round(v + (255 - v) * k);
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
};
/* ---- cuerpo de puntos ----
   Cada punto vive en una parte del cuerpo; se ilumina según hacia dónde mira, con luz de arriba a la izquierda. */
const HUE = [[11, 13, .15, .115], [13, 15, .11, .07], [12, 14, .15, .115], [14, 16, .11, .07], [15, 19, .075, .095], [16, 20, .075, .095], [23, 25, .235, .165], [25, 27, .155, .085], [24, 26, .235, .165], [26, 28, .155, .085]],
  PESO = [13, 10, 13, 10, 5, 5, 13, 9, 13, 9],
  NMAX = 14000;
const PERFIL = [[0, .5], [.08, .6], [.2, .585], [.42, .5], [.62, .43], [.8, .45], [1, .5]],
  ancho = (t) => {
    for (let i = 1; i < PERFIL.length; i++) if (t <= PERFIL[i][0]) {
      const [a, x] = PERFIL[i - 1], [b, y] = PERFIL[i];
      return x + ((y - x) * (t - a)) / (b - a);
    }
    return .5;
  };
const NUBE = (() => {
  const r = azar(77), N = new Float32Array(NMAX * 4), to = PESO.reduce((a, b) => a + b);
  for (let i = 0; i < NMAX; i++) {
    const q = r(), a = (r() * 2 - 1), t = r();
    let h, A = Math.sin(a * 1.45) / Math.sin(1.45), T = t;
    if (q < .13) {
      h = -1;
      const g = r() * TAU, d = Math.sqrt(r());
      A = Math.cos(g) * d;
      T = Math.sin(g) * d;
    } else if (q < .175) h = -3; else if (q < .46) h = -2; else {
      let z = r() * to;
      h = 0;
      while ((z -= PESO[h]) > 0) h++;
    }
    N.set([h, A, T, r()], i * 4);
  }
  return N;
})();
/* Lienzo propio: escribir los puntos directo en la imagen permite miles sin trabar la página */
let LZ, LX, IM, PX, EW = 0, EH = 0, EK = 1, sucio = null;
export function abreGente(W, H, w, h) {
  const k = Math.min(1, 1500 / w);
  w = Math.round(w * k);
  h = Math.round(h * k);
  if (!LZ || EW !== w || EH !== h) {
    LZ = document.createElement("canvas");
    LZ.width = EW = w;
    LZ.height = EH = h;
    LX = LZ.getContext("2d");
    IM = LX.createImageData(w, h);
    PX = new Uint32Array(IM.data.buffer);
  }
  EK = w / W;
  if (sucio) {
    const [a, b] = sucio;
    PX.fill(0, a * EW, b * EW);
  }
  sucio = [EH, 0];
}
export function cierraGente(c, W, H) {
  LX.putImageData(IM, 0, 0);
  c.drawImage(LZ, 0, 0, W, H);
}
const tinta = (h, k, al) => {
  const n = parseInt(h.slice(1), 16), f = (v) => Math.round(v + (255 - v) * k);
  return ((Math.round(al * 255) << 24) | (f(n & 255) << 16) | (f((n >> 8) & 255) << 8) | f(n >> 16)) >>> 0;
};
export function gente(P, u, col, bri, n = 6000, piso = 1e9) {
  const NT = 14,
    TI = Array.from({ length: NT }, (_, i) => {
      const l = i / (NT - 1);
      return tinta(col, Math.max(0, l - .52) * 1.45 + bri * .08, .3 + .7 * Math.min(1, l * 1.25));
    }),
    s = Math.max(1, Math.round(lim(u * .0165 * Math.sqrt(6000 / n), 1.1, 3.4) * EK)),
    cx = (P[7].x + P[8].x) / 2 * .55 + P[0].x * .45,
    cy = (P[7].y + P[8].y) / 2,
    A = P[11],
    B = P[12],
    D = P[23],
    E = P[24],
    ho = Math.min(D.v ?? 1, E.v ?? 1) > .3,
    mx = (A.x + B.x) / 2,
    my = (A.y + B.y) / 2,
    kx = ho ? (D.x + E.x) / 2 : mx,
    ky = ho ? (D.y + E.y) / 2 : my + u * 1.45,
    lado = Math.sign(A.x - B.x) || 1,
    giro = Math.atan2((A.y - B.y) * lado, Math.abs(A.x - B.x));
  n = Math.min(n, NMAX);
  for (let i = 0; i < n; i++) {
    const o = i * 4, h = NUBE[o], a = NUBE[o + 1], t = NUBE[o + 2], z = NUBE[o + 3];
    let x, y, l;
    if (h === -1) {
      const m = t > 0 ? 1 - t * t * .3 : 1;
      x = cx + a * u * .29 * m;
      y = cy + t * u * .4 - u * .03;
      const pelo = t < -.28 - a * a * .25;
      l = (1 - Math.hypot(a, t) ** 2.4 * .7 - a * .22) * (pelo ? .5 : 1);
      if (!pelo && Math.abs(t + .02) < .07 && Math.abs(Math.abs(a) - .4) < .14) l *= .35;
    }
    else if (h === -3) {
      x = cx + (mx - cx) * t + a * u * .13;
      y = cy + u * .28 + (my - cy - u * .24) * t;
      l = .55 - Math.abs(a) * .3;
    }
    else if (h === -2) {
      const w = ancho(t) * u * 1.04, X = mx + (kx - mx) * t, Y = my - u * .1 + (ky - my + u * .16) * t;
      x = X + a * w;
      y = Y + a * w * Math.sin(giro) * (1 - t) + (t < .12 ? a * a * u * .1 : 0);
      l = Math.sqrt(1 - a * a * .92) * (1 - t * .28) - a * .2;
      if (Math.abs(a) < .035) l *= .72;
      if (t > .955) l *= .5;
    }
    else {
      const [p, q, r0, r1] = HUE[h], S = P[p], T = P[q];
      if ((T.v ?? 1) < .3 || (S.v ?? 1) < .2) continue;
      const dx = T.x - S.x,
        dy = T.y - S.y,
        d = Math.hypot(dx, dy) || 1,
        b = h < 4 ? 1 + .22 * Math.sin(t * Math.PI) : 1,
        r = (r0 + (r1 - r0) * t) * u * b,
        e = h === 4 || h === 5 ? t * 1.5 : t * 1.04 - .02;
      x = S.x + dx * e - (dy / d) * a * r;
      y = S.y + dy * e + (dx / d) * a * r;
      l = Math.sqrt(1 - a * a * .94) - (-(dy / d) * a) * .22;
      if (h < 6) l += .1; else l *= .8;
    }
    if (y > piso) continue;
    const px = (x * EK) | 0, py = (y * EK) | 0;
    if (px < 0 || py < 0 || px + s >= EW || py + s >= EH) continue;
    const v = TI[lim(((l + (z - .5) * .3) * NT) | 0, 0, NT - 1)];
    if (py < sucio[0]) sucio[0] = py;
    if (py + s > sucio[1]) sucio[1] = py + s;
    for (let b = 0; b < s; b++) {
      const f = (py + b) * EW + px;
      for (let a2 = 0; a2 < s; a2++) PX[f + a2] = v;
    }
  }
}
/* ---- público y tarima, dibujados una sola vez y luego solo se mueven ---- */
let filas = null, fk = "";
export function publico(c, W, y, alto, t, bpm, luz) {
  const k = W + "x" + Math.round(alto);
  if (k !== fk) {
    fk = k;
    const r = azar(5);
    filas = [0, 1, 2].map((f) => {
      const L = document.createElement("canvas"), R = alto * (.17 + f * .06), h = Math.ceil(alto * 1.5);
      L.width = W + 80;
      L.height = h;
      const q = L.getContext("2d"), y0 = h - alto * (.62 - f * .16);
      let x = -R + r() * R;
      while (x < W + 90) {
        const z = R * (.86 + r() * .3),
          yy = y0 + (r() - .5) * R * .7,
          br = r() < .24,
          tono = ["#5f6fd0", "#7a5fc0", "#4a86c8", "#8a63b0"][Math.floor(r() * 4)];
        q.fillStyle = ["#0d1238", "#0a0e2c", "#070a20"][f];
        q.beginPath();
        q.ellipse(x, yy, z * .62, z * .8, 0, 0, TAU);
        q.fill();
        q.beginPath();
        q.ellipse(x, yy + z * 2.2, z * 1.35, z * 1.5, 0, 0, TAU);
        q.fill();
        if (br) {
          const s = r() < .5 ? -1 : 1;
          q.strokeStyle = q.fillStyle;
          q.lineWidth = z * .42;
          q.lineCap = "round";
          q.beginPath();
          q.moveTo(x + s * z * 1.05, yy + z * 1.4);
          q.lineTo(x + s * z * 1.35, yy - z * .9);
          q.stroke();
          q.beginPath();
          q.arc(x + s * z * 1.38, yy - z * 1.12, z * .28, 0, TAU);
          q.fill();
          if (r() < .4) {
            q.fillStyle = "#fff3c4";
            q.globalAlpha = .85;
            q.fillRect(x + s * z * 1.38 - z * .16, yy - z * 1.62, z * .32, z * .5);
            q.globalAlpha = 1;
          }
        }
        q.fillStyle = tono;
        const n = 46 - f * 6;
        for (let i = 0; i < n; i++) {
          const g = -Math.PI * (i / (n - 1)), e = r() * .1;
          q.globalAlpha = (.55 - f * .1) * (.5 + .5 * Math.sin(-g));
          q.fillRect(x + Math.cos(g) * z * (.62 - e), yy + Math.sin(g) * z * (.8 - e), 2, 2);
          if (i % 2) q.fillRect(x + Math.cos(g) * z * 1.33, yy + z * 2.2 + Math.sin(g) * z * 1.48, 2, 2);
        }
        q.globalAlpha = 1;
        x += z * (1.9 + r() * .7);
      }
      return L;
    });
  }
  const b = (t * bpm) / 60;
  filas.forEach((L, f) => {
    const h = Math.abs(Math.sin(b * Math.PI + f * 1.1)) * alto * (.025 + luz * .05);
    c.globalAlpha = 1;
    c.drawImage(L, -40 + Math.sin(b * Math.PI * .5 + f) * alto * .05, y - L.height + f * alto * .05 - h + alto * .1);
  });
}
