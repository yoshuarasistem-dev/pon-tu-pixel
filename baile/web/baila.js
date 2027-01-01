/* Baila con Lupe: cámara para cuatro, Lupe 3D, bailarines de puntos, música y pantallas. */
import { Escenario, Figura } from "./figura3d.js";
import { Cuerpo as Resorte, Luces, meta } from "./cuerpo.js";
import { Cuerpo as Lectura } from "./gestos.js";
import { Imita } from "./imita.js";
import { Ojos } from "./ojos.js";
import { abreGente, cierraGente, gente, publico, claro } from "./puntos.js";
import { PASOS, BAILES, ENTRA, ahora, cuerpo, donde, largo, Juez, pose } from "./pasos.js";
import { Musica, CANCIONES } from "./musica.js";
const $ = (i) => document.getElementById(i),
  L = $("lienzo"),
  c = L.getContext("2d"),
  T3 = $("tres"),
  ojo = $("ojo"),
  TAU = Math.PI * 2,
  lim = (v, a, b) => Math.max(a, Math.min(b, v)),
  calma = matchMedia("(prefers-reduced-motion: reduce)").matches,
  tel = matchMedia("(pointer: coarse)").matches;
const COLOR = ["#ffb02e", "#4fe3f5", "#ff6fa8", "#8dff8a"],
  NOM = ["Naranja", "Azul", "Rosa", "Verde"],
  DICE = ["", "Bien", "¡Muy bien!", "¡Perfecto!"];
let W,
  H,
  D,
  esc,
  lupe,
  modo = "portada",
  cual = "cumbia",
  t = 0,
  ult = 0,
  beat = 0,
  pulso = 0,
  luz = 0.3,
  chispas = [],
  letras = [],
  grano = 9000,
  msD = 16,
  cal = 1,
  lugar = null,
  A = null,
  M = null,
  salida = null,
  son = true,
  reloj = 0,
  fin = null;
const alto = () => H > W * 1.05, baila = () => modo === "baila" || modo === "ver";
function mide() {
  D = Math.min(tel ? 1.5 : 1.6, devicePixelRatio || 1);
  W = innerWidth;
  H = innerHeight;
  L.width = Math.round(W * D);
  L.height = Math.round(H * D);
  c.setTransform(D, 0, 0, D, 0, 0);
  lugar = null;
  pared = null;
}
addEventListener("resize", mide);
const aviso = (s, d = 2.5) => {
  const n = $("aviso");
  if (n.textContent !== s) n.textContent = s;
  n.classList.add("ver");
  reloj = d;
};

// ---------- personas frente a la cámara ----------
let J = [], nid = 1, flujo = null;
const V = new Ojos(ojo, { ancho: 2.7, metros: true }),
  FALLA = {
    NotAllowedError: "La cámara no tiene permiso. Actívala junto a la dirección de la página.",
    NotFoundError: "No encontré una cámara. Puedes ver los pasos sin cámara.",
    NotReadableError: "Otro programa está usando la cámara. Ciérralo e inténtalo otra vez."
  };
const asp = () => ojo.videoWidth / ojo.videoHeight || 4 / 3,
  mideP = (P) => {
    const a = P[11],
      b = P[12],
      h = P[23],
      k = P[24],
      x = 1 - (a.x + b.x) / 2,
      y = (a.y + b.y) / 2,
      u = Math.hypot(a.x - b.x, (a.y - b.y) / asp()),
      tl = (h.v > 0.5 && k.v > 0.5 ? Math.hypot((h.x + k.x - a.x - b.x) / 2, (h.y + k.y - a.y - b.y) / 2 / asp()) : 0) * 0.76;
    return { x, y, u: Math.max(u, tl), ok: a.v > 0.5 && b.v > 0.5 && x > -0.02 && x < 1.02 };
  };
function lee(j, P, Wm, dt) {
  const v = mideP(P);
  j.rx = v.x;
  j.ry = v.y;
  j.u += (v.u - j.u) * (1 - Math.exp(-dt * (v.u > j.u ? 4 : 1.2)));
  j.cu.paso(P.map((p) => ({ x: p.x, y: p.y, visibility: p.v })), Wm || P.map((p) => ({ x: p.x - 0.5, y: p.y - 0.5, z: 0 })), dt, asp());
  j.falta = 0;
  j.edad += dt;
  j.leido = t;
  if (modo === "baila" && M) j.juez.ve(beat - (0.07 + V.ms / 1000) / M.neg, j.cu.P.map((p) => ({ x: p.x * asp(), y: p.y, v: p.v })));
}
V.todos = (Q, dt, Ws) => {
  if (!flujo) return;
  const N = Q.map((P, i) => ({ P, W: Ws?.[i], m: mideP(P) })).filter((q) => q.m.ok && q.m.u > 0.022).sort((a, b) => b.m.u - a.m.u),
    libres = new Set(J);
  for (const n of N.slice(0, 6)) {
    let k = null, d = Math.max(0.09, n.m.u * 1.3);
    for (const j of libres) {
      const z = Math.hypot(n.m.x - j.rx, (n.m.y - j.ry) / asp());
      if (z < d) {
        d = z;
        k = j;
      }
    }
    if (k) {
      libres.delete(k);
      if (!(V.S.some((s) => s.id === k.id) && t - k.leido < 0.35)) lee(k, n.P, n.W, dt);
    } else if (J.length < 4 && !J.some((j) => Math.hypot(n.m.x - j.rx, (n.m.y - j.ry) / asp()) < n.m.u * 0.8)) {
      const ci = [0, 1, 2, 3].find((q) => !J.some((j) => j.ci === q));
      const j = {
        id: nid++,
        ci,
        color: COLOR[ci],
        rx: n.m.x,
        ry: n.m.y,
        u: n.m.u,
        cu: new Lectura(),
        juez: guarda[ci] || new Juez(),
        brillo: 0,
        falta: 0,
        edad: 0,
        leido: -9,
        V: null,
        sx: null
      };
      J.push(j);
      lee(j, n.P, n.W, dt);
    }
  }
  for (const j of libres) if (!(V.S.some((s) => s.id === j.id) && t - j.leido < 0.5)) j.falta += dt;
  J = J.filter((j) => {
    if (j.falta < 1.4) return true;
    if (modo === "baila") guarda[j.ci] = j.juez;
    return false;
  });
};
V.uno = (id, P, dt, Wm) => {
  const j = J.find((q) => q.id === id), v = mideP(P);
  if (!j || !flujo || !v.ok || Math.hypot(v.x - j.rx, (v.y - j.ry) / asp()) > j.u * 1.3 || v.u < j.u * 0.35) return false;
  if (J.some((o) => o !== j && Math.hypot(v.x - o.rx, v.y - o.ry) < Math.hypot(v.x - j.rx, v.y - j.ry))) return false;
  lee(j, P, Wm, dt);
  return true;
};
let guarda = {};
async function abreCamara() {
  aviso("Permite la cámara en el aviso del navegador.", 60);
  try {
    flujo = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 }, facingMode: "user" }, audio: false });
  } catch (e) { throw Error(FALLA[e.name] || "No se pudo abrir la cámara."); }
  ojo.srcObject = flujo;
  await ojo.play().catch(() => { });
  aviso("Preparando la pista…", 60);
  try { await V.prepara(); } catch (e) {
    console.warn(String(e));
    throw Error("No se pudo cargar el lector de la cámara. Recarga la página.");
  }
  V.nuevo();
}
const cierraCamara = () => {
  flujo?.getTracks().forEach((q) => q.stop());
  flujo = null;
  ojo.srcObject = null;
  J = [];
};

/* De la lectura a un bailarín parado en su lugar del escenario: mismos movimientos, tamaño parejo y con piernas aunque no se vean. Metros desde el piso. */
function enPista(j, dt) {
  const P = j.cu.P, v = j.cu.v, a = asp();
  if (!P) return null;
  const m = (j.u * a) / 0.38, sx = ((P[11].x + P[12].x) / 2) * a, sy = (P[11].y + P[12].y) / 2;
  if (j.cx === undefined) {
    j.cx = sx;
    j.by = sy;
  }
  j.cx += (sx - j.cx) * (1 - Math.exp(-dt * 0.8));
  const d = (j.by - sy) / m;
  j.by += (sy - j.by) * (1 - Math.exp(-dt * (Math.abs(d) < 0.07 ? 1.5 : 0.25)));
  const pi = [25, 26, 27, 28].every((i) => v[i] > 0.45), ca = v[23] > 0.45 && v[24] > 0.45, Q = [];
  const hz = 1.41 + lim(d, -0.45, 0.42), X = (p) => (p.x * a - j.cx) / m;
  if (pi) {
    const ty = Math.max(P[27].y, P[28].y),
      al = (ty - sy) / m,
      k = lim(al, 1.0, 1.55) / Math.max(0.2, al),
      sa = Math.max(0, d - 0.07);
    for (let i = 0; i < 33; i++) Q[i] = { x: X(P[i]), z: 0.07 + ((ty - P[i].y) / m) * k + sa, v: v[i] };
    return Q;
  }
  for (let i = 0; i < 33; i++) Q[i] = { x: X(P[i]), z: hz + (sy - P[i].y) / m, v: v[i] };
  const E = cuerpo(pose("espera", baila() ? beat : t * 1.6)),
    ox = lim(X({ x: sx / a }), -0.5, 0.5),
    sa = Math.max(0, d - 0.1);
  if (!ca) {
    Q[23] = { x: ox - 0.11, z: hz - 0.5, v: 1 };
    Q[24] = { x: ox + 0.11, z: hz - 0.5, v: 1 };
  }
  for (const [r, tb, cd, s] of [[25, 27, 23, -1], [26, 28, 24, 1]]) {
    const tx = ox + s * 0.16,
      tz = 0.07 + sa + (E[tb][2] - 0.07) * 0.6,
      dx = tx - Q[cd].x,
      dz = tz - Q[cd].z,
      l = Math.hypot(dx, dz),
      f = Math.sqrt(Math.max(0, 0.1764 - (Math.min(l, 0.839) / 2) ** 2));
    Q[r] = { x: (tx + Q[cd].x) / 2 + s * f * 0.45, z: (tz + Q[cd].z) / 2, v: 1 };
    Q[tb] = { x: tx, z: tz, v: 1 };
  }
  return Q;
}

// ---------- dónde va cada quien ----------
function lugares(n) {
  const a = alto(), pie = a ? 0.79 : 0.845;
  if (modo === "portada") return a ? { l: [0.5, 0.49, 0.44], p: [[0.14, 0.455, 0.21], [0.86, 0.455, 0.21]] } : { l: [0.72, 0.86, 0.78], p: [[0.52, 0.8, 0.5], [0.92, 0.8, 0.5]] };
  if (modo === "ver") return a ? { l: [0.5, 0.74, 0.46], p: [[0.13, 0.66, 0.26], [0.87, 0.66, 0.26]] } : { l: [0.5, pie, 0.74], p: [[0.13, 0.8, 0.52], [0.3, 0.77, 0.44], [0.7, 0.77, 0.44], [0.87, 0.8, 0.52]] };
  if (modo === "imita") return a ? { l: [0.5, 0.66, 0.46], p: [[0.15, 0.8, 0.17], [0.38, 0.8, 0.17], [0.62, 0.8, 0.17], [0.85, 0.8, 0.17]].slice(0, n) } : { l: [0.5, pie, 0.74], p: [[0.12, pie, 0.42], [0.88, pie, 0.42], [0.25, pie, 0.42], [0.75, pie, 0.42]].slice(0, n).sort((x, y) => x[0] - y[0]) };
  if (a) return { l: [0.5, 0.515, 0.34], p: [[], [[0.5, pie, 0.3]], [[0.27, pie, 0.27], [0.73, pie, 0.27]], [[0.19, pie, 0.23], [0.5, pie, 0.23], [0.81, pie, 0.23]], [[0.14, pie, 0.2], [0.38, pie, 0.2], [0.62, pie, 0.2], [0.86, pie, 0.2]]][n] };
  return { l: [[0.5, 0.33, 0.5, 0.37, 0.5][n], n > 2 ? 0.8 : pie, n > 2 ? 0.7 : 0.74], p: [[], [[0.67, pie, 0.68]], [[0.19, pie, 0.66], [0.81, pie, 0.66]], [[0.13, pie, 0.6], [0.64, pie, 0.6], [0.87, pie, 0.6]], [[0.11, pie, 0.57], [0.29, pie, 0.57], [0.71, pie, 0.57], [0.89, pie, 0.57]]][n] };
}
const tupido = (S) => Math.max(1500, 6000 * (S * 0.38 * 0.0098) ** 2);   // tantos puntos como quepan sin volverse polvo
const hacia = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);

// ---------- escenario ----------
let pared = null;
function muro(b, C) {   // pantalla gigante de focos: dibujos que se mueven suave, nunca parpadean
  const pw = Math.max(9, Math.round(W / 92)),
    cols = Math.ceil(W / pw),
    fil = Math.round((H * (alto() ? 0.5 : 0.62)) / pw),
    w = cols * pw,
    h = fil * pw;
  if (!pared || pared.w !== w || pared.h !== h) {
    const mk = (x, y) => {
      const q = document.createElement("canvas");
      q.width = x;
      q.height = y;
      return q;
    },
      a = mk(cols, fil),
      g = mk(w, h),
      ma = mk(w, h),
      m = ma.getContext("2d");
    m.fillStyle = "#fff";
    for (let i = 0; i < cols; i++) for (let k = 0; k < fil; k++) {
      m.beginPath();
      m.arc((i + 0.5) * pw, (k + 0.5) * pw, pw * 0.27, 0, TAU);
      m.fill();
    }
    pared = { a, x: a.getContext("2d"), g, gx: g.getContext("2d"), ma, w, h, im: a.getContext("2d").createImageData(cols, fil) };
  }
  const col = C.map((q) => parseInt(q.slice(1), 16)).map((n) => [n >> 16, (n >> 8) & 255, n & 255]),
    d = pared.im.data,
    n = baila() ? Math.floor(Math.max(0, b) / 16) : Math.floor(t / 9),
    f = baila() ? lim(((Math.max(0, b) / 16) % 1) * 6, 0, 1) : lim(((t / 9) % 1) * 5, 0, 1),
    ar = fil * 0.52,
    tt = b * 0.5;
  const F = [(x, y) => 0.5 + 0.5 * Math.sin(x * 0.16 + y * 0.22 - tt * 1.6), (x, y) => {
    const r = Math.hypot(x - cols / 2, (y - ar) * 1.15);
    return 0.5 + 0.5 * Math.cos(r * 0.34 - tt * Math.PI);
  }, (x, y) => {
    const e = 0.35 + 0.3 * Math.sin(x * 0.7 + tt * 1.3) * Math.sin(x * 0.23 - tt * 0.7) + 0.22 * pulso * Math.cos(x * 1.9);
    return lim((e - (fil - y) / fil) * 5, 0, 1);
  }, (x, y) => {
    const q = Math.abs(((x + tt * 2) % 16) - 8) + Math.abs(((y + 4) % 12) - 6) * 1.25;
    return lim(1 - Math.abs(q - 5.2 - pulso * 0.8) * 0.5, 0, 1);
  }],
    g1 = F[n % 4],
    g0 = F[(n + 3) % 4];
  for (let y = 0, o = 0; y < fil; y++) {
    const ve = Math.min(1, (fil - y) / (fil * 0.3));
    for (let x = 0; x < cols; x++, o += 4) {
      const v = (g0(x, y) * (1 - f) + g1(x, y) * f) ** 1.6,
        z = (x / cols + y / fil + tt * 0.03) % 1,
        i = Math.floor(z * 3),
        k = z * 3 - i,
        p = col[i],
        q = col[(i + 1) % 3],
        l = (0.1 + v * (0.42 + luz * 0.2)) * (0.35 + 0.65 * ve);
      d[o] = (p[0] + (q[0] - p[0]) * k) * l + 8;
      d[o + 1] = (p[1] + (q[1] - p[1]) * k) * l + 11;
      d[o + 2] = (p[2] + (q[2] - p[2]) * k) * l + 30;
      d[o + 3] = 255;
    }
  }
  pared.x.putImageData(pared.im, 0, 0);
  const G = pared.gx;
  G.globalCompositeOperation = "copy";
  G.imageSmoothingEnabled = false;
  G.drawImage(pared.a, 0, 0, w, h);
  G.globalCompositeOperation = "destination-in";
  G.drawImage(pared.ma, 0, 0);
  c.drawImage(pared.g, 0, 0);
}
function pista(b, C, y0) {
  const g = c.createLinearGradient(0, y0, 0, H);
  g.addColorStop(0, "#131a47");
  g.addColorStop(0.5, "#0c1130");
  g.addColorStop(1, "#070a20");
  c.fillStyle = g;
  c.fillRect(0, y0, W, H - y0);
  c.save();
  c.globalCompositeOperation = "lighter";
  const fx = W / 2, al = H - y0;
  for (let k = 0; k < 9; k++) {
    const q = ((k + (b * 0.25)) % 9) / 9, r = q * q * W * 0.75 + 20, n = Math.min(150, Math.round(r / 3.2));
    c.fillStyle = C[k % 3];
    c.globalAlpha = Math.sin(q * Math.PI) * (0.4 + luz * 0.25);
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU, x = fx + Math.cos(a) * r, y = y0 + al * 0.42 + Math.sin(a) * r * 0.24;
      if (y > y0 + 2) c.fillRect(x, y, 2.2 + q * 1.6, 2 + q);
    }
  }
  c.restore();
}
function haces(C) {
  c.save();
  c.globalCompositeOperation = "lighter";
  const n = alto() ? 4 : 6;
  for (let i = 0; i < n; i++) {
    const x = W * ((i + 0.5) / n),
      a = Math.sin(t * 0.55 + i * 1.7) * 0.32,
      r = H * 0.95,
      w = 0.085,
      k = C[i % 3],
      q = c.createRadialGradient(x, -20, 0, x, -20, r);
    q.addColorStop(0, k + "50");
    q.addColorStop(1, k + "00");
    c.fillStyle = q;
    c.beginPath();
    c.moveTo(x - 5, -20);
    c.lineTo(x + Math.sin(a - w) * r, Math.cos(a - w) * r);
    c.lineTo(x + Math.sin(a + w) * r, Math.cos(a + w) * r);
    c.lineTo(x + 5, -20);
    c.fill();
  }
  c.restore();
}
function sombra(x, y, S, col, k = 1) {
  const r = S * 0.42, g = c.createRadialGradient(0, 0, 0, 0, 0, r);
  g.addColorStop(0, col + "66");
  g.addColorStop(1, col + "00");
  c.save();
  c.translate(x, y);
  c.scale(1, 0.24);
  c.globalAlpha = k;
  c.fillStyle = g;
  c.beginPath();
  c.arc(0, 0, r, 0, TAU);
  c.fill();
  c.strokeStyle = col;
  c.globalAlpha = 0.75 * k;
  c.lineWidth = 3;
  c.beginPath();
  c.arc(0, 0, r * 0.72, 0, TAU);
  c.stroke();
  c.restore();
}

// ---------- Lupe ----------
const imi = new Imita(),
  res = new Resorte(),
  falso = { hay: true, torso: true, piernas: true, asp: 1, v: new Array(33).fill(1), manos: [], ve: () => true, brazo: () => true };
function bailaLupe(q, dt) {
  const B = cuerpo(q);
  falso.M = B;
  falso.P = B.map((p) => ({ x: 0.5 + p[0] * 0.4, y: 0.95 - p[2] * 0.4, v: 1 }));
  const k = Math.sin((q.le * Math.PI) / 180) * 0.03;
  falso.P[7].y -= k;
  falso.P[8].y += k;
  imi.pon(lupe, falso, dt, pulso);
}
const marco = { x: 0, y: 0, w: 1, h: 1 };
function pintaLupe(l) {
  const al = l[2] * H * 1.3, w = al * 1.12, px = Math.round(al * D * cal);
  if (Math.abs(T3.height - px) > 3) {
    T3.height = px;
    T3.width = Math.round(px * 1.12);
  }
  esc.ojo = [Math.sin(t * 0.25) * 0.35, -9.4, 2.2];
  esc.mira = [0, 0, 2.06];
  esc.fov = 28;
  lupe.pantalla = 0.66 + pulso * 0.2;
  esc.dibuja([lupe], "sombra");
  const p0 = esc.proyecta([0, 0, 0]);
  marco.w = w;
  marco.h = al;
  marco.x = l[0] * W - w / 2;
  marco.y = l[1] * H - p0[1] * al;
  c.drawImage(T3, marco.x, marco.y, w, al);
}
const punto = (p) => {
  const q = esc.proyecta(p);
  return { x: marco.x + q[0] * marco.w, y: marco.y + q[1] * marco.h, e: marco.h / q[2] };
};

// ---------- luces que se tocan (cuando Lupe te imita) ----------
let luces = new Luces(), sigLuz = 6, estela = { izq: [], der: [] }, rat = null, turno = 0;
for (const e of ["pointermove", "pointerdown"]) L.addEventListener(e, (q) => (rat = { x: q.clientX / W, y: q.clientY / H }));
function juegaLuces(dt) {
  const P = {};
  for (const [l, m] of [["izq", [-0.64, -0.12, 1.4]], ["der", [0.7, -0.21, 1.58]]]) {
    P[l] = lupe.alMundo(lupe.punto("mano_" + l, m));
    estela[l].push(punto(P[l]));
    if (estela[l].length > 16) estela[l].shift();
  }
  const CO = { izq: COLOR[0], der: COLOR[1] };
  while (sigLuz < beat + 2.2) {
    luces.nace(sigLuz, Math.floor(beat / 32));
    sigLuz += 2;
  }
  luces.rad = 0.36;
  luces.dx = lupe.pos[0] * 0;
  for (const e of luces.paso(beat, P)) if (e.tipo === "toca") {
    const q = punto(e.o.p);
    M.tin(e.justo ? 3 : 2, q.x / W);
    letras.push({ x: q.x, y: q.y - 26, s: e.justo ? "¡Justo!" : "Bien", t: 0, col: CO[e.o.l], g: 1 });
    brota(q.x, q.y, CO[e.o.l], 22);
    luz = Math.min(1, luz + 0.3);
  }
  $("puntos").textContent = luces.puntos.toLocaleString("es-MX");
  $("racha").textContent = luces.racha > 1 ? luces.racha + " seguidas" : "";
  c.save();
  c.globalCompositeOperation = "lighter";
  c.lineCap = "round";
  for (const l in estela) for (let i = 1; i < estela[l].length; i++) {
    const E = estela[l], f = i / E.length;
    c.strokeStyle = CO[l];
    c.globalAlpha = f * f * 0.5;
    c.lineWidth = 2 + f * 12;
    c.beginPath();
    c.moveTo(E[i - 1].x, E[i - 1].y);
    c.lineTo(E[i].x, E[i].y);
    c.stroke();
  }
  for (const o of luces.L) {
    const fa = o.beat - beat;
    if (fa > 2) continue;
    const q = punto(o.p), r = q.e * 0.3, k = Math.max(0, fa);
    c.globalAlpha = Math.min(1, (2 - fa) * 1.6) * (fa < 0 ? Math.max(0, 1 + fa / 0.9) : 1);
    const g = c.createRadialGradient(q.x, q.y, 0, q.x, q.y, r * 1.5);
    g.addColorStop(0, CO[o.l] + "99");
    g.addColorStop(1, CO[o.l] + "00");
    c.fillStyle = g;
    c.beginPath();
    c.arc(q.x, q.y, r * 1.5, 0, TAU);
    c.fill();
    c.strokeStyle = "#fff";
    c.lineWidth = 3;
    c.beginPath();
    c.arc(q.x, q.y, r * 0.62, 0, TAU);
    c.stroke();
    c.strokeStyle = CO[o.l];
    c.lineWidth = 5;
    c.beginPath();
    c.arc(q.x, q.y, r * (0.62 + k * 0.95), 0, TAU);
    c.stroke();
  }
  c.restore();
}
const brota = (x, y, col, n) => {
  if (!calma) for (let i = 0; i < n; i++) {
    const a = Math.random() * TAU, v = 60 + Math.random() * 260;
    chispas.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 90, v: 0.5 + Math.random() * 0.7, r: 1.4 + Math.random() * 2.4, col });
  }
};

// ---------- letreros ----------
function caja(x, y, w, h, a = 0.8) {
  c.globalAlpha = a;
  c.fillStyle = "#080c24";
  c.beginPath();
  c.roundRect(x, y, w, h, 12);
  c.fill();
  c.globalAlpha = 1;
}
const letra = (s, x, y, t2, col = "#fff", al = "left", pe = 700) => {
  c.font = `${pe} ${t2}px Bahnschrift,"Arial Narrow",Arial,sans-serif`;
  c.textAlign = al;
  c.fillStyle = col;
  c.fillText(s, x, y);
};
function figurita(q, x, y, S, col, n) {
  gente(aPix(cuerpo(q).map((p) => ({ x: p[0], z: p[2], v: 1 })), x, y, S), S * 0.38, col, 0.5, n);
}
const aPix = (Q, x, y, S) => Q.map((p) => ({ x: x + p.x * S, y: y - p.z * S, v: p.v }));
function tablero(w, C) {
  const a = alto(),
    e = a ? 0.62 : J.length > 2 ? 0.72 : 1,
    x = a ? 10 : 22,
    y = a ? 54 : 22,
    bw = 168 * e,
    bh = 190 * e;
  if (w.sigue) {
    caja(x, y, bw, bh);
    c.globalAlpha = 0.9;
    letra(w.falta < 4.02 ? "Ya casi: " + Math.ceil(w.falta) : "Sigue", x + 14 * e, y + 26 * e, 17 * e, w.falta < 4.02 ? "#ffd27a" : "#b9c4ea");
    letra(PASOS[w.sigue].n, x + 14 * e, y + bh - 14 * e, 20 * e);
    c.globalAlpha = 1;
    tab = () => figurita(pose(w.sigue, beat), x + bw / 2, y + bh - 38 * e, 66 * e, C[1], 1500);
  } else tab = null;
  const p = lim(beat / largo(cual), 0, 1);
  c.globalAlpha = 0.25;
  c.fillStyle = "#fff";
  c.fillRect(0, 0, W, 5);
  c.globalAlpha = 1;
  c.fillStyle = C[0];
  c.fillRect(0, 0, W * p, 5);
  if (w.n >= 0 && w.b < 7 && w.id !== "final") {
    const f = Math.min(1, w.b * 3) * Math.min(1, (7 - w.b) * 1.5);
    c.globalAlpha = f;
    c.shadowColor = "#080c24";
    c.shadowBlur = 14;
    letra(PASOS[w.id].n, a ? (W + 114) / 2 : W / 2, a ? 92 : 62, a ? 29 : 46, "#fff", "center", 800);
    c.shadowBlur = 0;
    c.globalAlpha = 1;
  }
  if (w.n < 0 && beat >= 4 && beat < 8) {
    const q = beat % 1;
    c.globalAlpha = 1 - q * 0.7;
    letra(String(8 - Math.floor(beat)), W / 2, H * 0.4, (a ? 120 : 170) * (1 - q * 0.15), "#fff", "center", 800);
    c.globalAlpha = 1;
  }
}
let tab = null;
function espejo() {
  if (!flujo || ojo.readyState < 2) return;
  const w = alto() ? 92 : 170,
    h = (w * ojo.videoHeight) / ojo.videoWidth,
    x = W - w - (alto() ? 12 : 22),
    y = alto() ? 64 : 22;
  c.save();
  c.beginPath();
  c.roundRect(x, y, w, h, 10);
  c.clip();
  c.save();
  c.translate(x + w, y);
  c.scale(-1, 1);
  c.drawImage(ojo, 0, 0, w, h);
  c.restore();
  for (const j of J) {
    c.fillStyle = j.color;
    c.beginPath();
    c.arc(x + j.rx * w, y + Math.max(8, (j.ry - j.u * asp() * 1.9) * h), 5, 0, TAU);
    c.fill();
  }
  c.restore();
}
function guia() {
  if (reloj > 0) return;
  const d = baila() && beat > ENTRA - 1;
  if (modo === "ver" || modo === "portada" || fin) return;
  if (!flujo) {
    if (modo === "imita" && beat < 14) aviso("Mueve el ratón o el dedo: Lupe te sigue.", 0.3);
    return;
  }
  if (!J.length) return aviso("Pónganse frente a la cámara. Caben de 1 a 4 personas.", 0.3);
  if (d) return;
  const s = J.length > 1;
  if (J.some((j) => j.cu.v[25] < 0.4 && j.u > 0.17)) return aviso(s ? "Den un pasito hacia atrás." : "Da un pasito hacia atrás.", 0.3);
  if (modo === "baila" && beat < ENTRA) return aviso(s ? "Copien a Lupe como en un espejo." : "Copia a Lupe como en un espejo.", 0.3);
  if (modo === "imita" && beat < 20) aviso("Lupe copia a quien tiene el aro brillante. Toquen las luces.", 0.3);
}

// ---------- cada cuadro ----------
function avanza(dt) {
  t += dt;
  reloj -= dt;
  if (reloj <= 0) $("aviso").classList.remove("ver");
  if (M) M.tic();
  const act = baila() || modo === "imita";
  beat = act && M && M.activa ? Math.max(0, M.tiempo()) : act ? beat : t * 1.6;
  const fr = beat % 1;
  pulso = Math.max(0, 1 - fr * 2.2) ** 1.5;
  luz += (0.25 - luz) * (1 - Math.exp(-dt * 1.2));
  if (flujo) V.mira(J, 1);
  if (baila() && beat > largo(cual) - 1 && !fin) termina();
  guia();
  const C = CANCIONES[cual].col, a = alto(), n = flujo ? J.length : 0, G = lugares(n);
  if (!lugar) lugar = { l: G.l, p: G.p.map((q) => [...q]) };
  const k = 1 - Math.exp(-dt * 4);
  lugar.l = hacia(lugar.l, G.l, k);
  const y0 = H * (a ? 0.47 : 0.6);
  c.globalAlpha = 1;
  c.fillStyle = "#090d28";
  c.fillRect(0, 0, W, y0 + 2);
  muro(beat, C);
  pista(beat, C, y0);
  haces(C);
  if (!lupe) return;
  const w = baila() ? donde(cual, beat) : null,
    q = baila() ? ahora(cual, beat) : modo === "portada" ? ahora("neon", ENTRA + ((t * 1.75) % 104)) : null;
  // Lupe
  if (q) bailaLupe(q, dt); else {
    const E = [...J].sort((x, y) => x.ci - y.ci);
    turno = Math.floor(beat / 16);
    const j = E[turno % Math.max(1, E.length)];
    if (j && j.cu.hay) imi.pon(lupe, j.cu, dt, pulso), (j.guia = t), (j.lx = j.lx === undefined ? lupe.pos[0] : j.lx + (lupe.pos[0] - j.lx) * (1 - Math.exp(-dt * 0.6))), (lupe.pos[0] -= j.lx); else {
      const R = {};
      if (!flujo && rat) {
        const m = Math.min(rat.x, 1 - rat.x);
        R.izq = meta("izq", m, rat.y);
        R.der = meta("der", 1 - m, rat.y);
      }
      const S = Math.max(1, Math.ceil(dt / 0.012));
      for (let i = 0; i < S; i++) res.paso(dt / S, R, pulso, beat);
      lupe.pos = [0, 0, 0];
      res.pon(lupe);
    }
  }
  sombra(lugar.l[0] * W, lugar.l[1] * H, lugar.l[2] * H * 0.95, C[2], 0.8);
  pintaLupe(lugar.l);
  // bailarines de puntos
  abreGente(W, H, L.width, L.height);
  tab = null;
  if (w) { tablero(w, C); }
  if (tab) tab();
  const g2 = Math.round(grano / Math.max(1, (n || G.p.length) * 0.62));
  if (!n && modo !== "imita" && !(modo === "baila")) G.p.forEach((p, i) => {
    const S = (p[2] * H) / 1.75, x = p[0] * W, y = p[1] * H;
    sombra(x, y, S * 1.1, COLOR[i], 0.5);
    gente(aPix(cuerpo(q).map((m) => ({ x: m[0], z: m[2], v: 1 })), x, y, S), S * 0.38, COLOR[i], 0.35 + pulso * 0.15, Math.min(g2, tupido(S) * 0.9));
  });
  const O = [...J].sort((x, y) => x.rx - y.rx);
  O.forEach((j, i) => {
    const p = G.p[i];
    if (!p) return;
    j.sl = j.sl ? hacia(j.sl, p, k) : [...p];
    const Q = enPista(j, dt);
    if (!Q) return;
    const kk = 1 - Math.exp(-dt * 24);
    j.V = j.V ? j.V.map((v, m) => ({ x: v.x + (Q[m].x - v.x) * kk, z: v.z + (Q[m].z - v.z) * kk, v: Q[m].v })) : Q;
    const S = (j.sl[2] * H) / 1.75, x = j.sl[0] * W, y = j.sl[1] * H;
    j.brillo += (0.3 - j.brillo) * (1 - Math.exp(-dt * 2));
    j.px = x;
    j.py = y;
    j.S = S;
    sombra(x, y, S * 1.15, j.color, j.guia === t ? 1.25 : 0.7);
    const ap = Math.min(1, j.edad * 1.5) * (j.falta > 0.5 ? 0.5 : 1);
    gente(aPix(j.V, x, y, S), S * 0.38, j.color, 0.3 + j.brillo * 0.6, Math.round(Math.min(g2, tupido(S)) * ap));
  });
  cierraGente(c, W, H);
  if (modo === "baila" && !fin) for (const j of J) for (const e of j.juez.paso(cual, beat)) {
    if (e.nivel) {
      j.brillo = Math.min(1, j.brillo + 0.25 * e.nivel);
      luz = Math.min(1, luz + 0.07 * e.nivel);
      if (e.nivel > 1) {
        M.tin(e.nivel, (j.px || W / 2) / W);
        brota(j.px, j.py - j.S * 1.2, j.color, e.nivel * 6);
      }
    }
    if (!e.sin && e.nivel && j.px) letras = letras.filter((q) => q.de !== j.id), letras.push({ de: j.id, x: j.px, y: Math.max(a ? 190 : 120, j.py - j.S * 1.9), s: DICE[e.nivel], t: 0, col: j.color, g: 0.6 + e.nivel * 0.13 });
  }
  if (modo === "imita") juegaLuces(dt);
  if (modo === "baila") for (const j of J) if (j.px) {
    const s = a ? 15 : 19;
    c.globalAlpha = 0.95;
    letra(j.juez.puntos.toLocaleString("es-MX"), j.px, j.py + s * 1.5, s * 1.25, j.color, "center", 800);
    if (j.juez.racha > 3) letra(j.juez.racha + " seguidos", j.px, j.py + s * 2.55, s * 0.78, "#fff", "center", 600);
    c.globalAlpha = 1;
  }
  c.save();
  c.globalCompositeOperation = "lighter";
  chispas = chispas.filter((s) => (s.v -= dt) > 0).slice(-260);
  for (const s of chispas) {
    s.vy += 380 * dt;
    s.x += s.vx * dt;
    s.y += s.vy * dt;
    c.globalAlpha = Math.min(1, s.v * 2) * 0.9;
    c.fillStyle = s.col;
    c.beginPath();
    c.arc(s.x, s.y, s.r, 0, TAU);
    c.fill();
  }
  c.restore();
  letras = letras.filter((s) => (s.t += dt) < 0.85);
  for (const s of letras) {
    const f = s.t / 0.85;
    c.globalAlpha = 1 - f * f;
    c.shadowColor = "#080c24";
    c.shadowBlur = 12;
    letra(s.s, s.x, s.y - f * 34, (a ? 26 : 36) * s.g, claro(s.col, 0.35), "center", 800);
    c.shadowBlur = 0;
  }
  c.globalAlpha = 1;
  publico(c, W, H, H * (a ? 0.07 : 0.115), t, CANCIONES[cual].bpm, luz);
  espejo();
}
/* Medidor: primero baja los puntos, luego la nitidez de Lupe. Nunca baja la cuenta de cuadros a propósito. */
let malos = 0, buenos = 0;
requestAnimationFrame(function cuadro(ms) {
  const d = ms - ult;
  ult = ms;
  if (d < 400) msD += (Math.min(d, 90) - msD) * 0.05;
  if (msD > 34 && ++malos > 70) {
    malos = 0;
    msD = 26;
    if (grano > 3000) grano = Math.round(grano * 0.7); else if (cal > 0.5) cal -= 0.15;
  } else if (msD < 18.5 && ++buenos > 400 && grano < 9000) {
    buenos = 0;
    grano = Math.min(9000, Math.round(grano * 1.2));
  }
  avanza(Math.min(0.05, d / 1000 || 0));
  requestAnimationFrame(cuadro);
});

// ---------- empezar, terminar y botones ----------
function despierta() {
  if (!A) {
    A = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: "interactive" });
    salida = A.createMediaStreamDestination();
    M = new Musica(A, salida);
  }
  if (A.state === "suspended") A.resume();
  M.fin.gain;
}
async function empieza(m) {
  despierta();
  M.para();
  fin = null;
  guarda = {};
  $("portada").hidden = $("fin").hidden = true;
  const con = m !== "ver";
  try {
    if (con && !flujo) {
      modo = "espera";
      await abreCamara();
    } else aviso("Preparando la música…", 60);
  } catch (e) {
    cierraCamara();
    if (m !== "imita") return sale(e.message);
    aviso(e.message, 4);
  }
  await M.prepara(cual);
  reloj = 0;
  for (const j of J) j.juez = new Juez();
  luces = new Luces();
  sigLuz = 10;
  estela = { izq: [], der: [] };
  letras = [];
  lugar = null;
  imi.base = null;
  modo = m;
  $("mandos").hidden = false;
  $("marca").hidden = m !== "imita";
  M.arranca(cual, A.currentTime + 0.5);
  if (!son) M.sal.gain.value = 0;
}
function termina() {
  if (modo === "ver") { fin = { ver: true }; } else {
    const T = [...J, ...Object.entries(guarda).filter(([ci]) => !J.some((j) => j.ci === +ci)).map(([ci, juez]) => ({ ci: +ci, juez, color: COLOR[ci] }))].filter((j) => j.juez.max > 600).sort((x, y) => y.juez.puntos - x.juez.puntos);
    fin = { T };
  }
  const q = $("quien");
  q.textContent = "";
  for (const j of fin.T || []) {
    const li = document.createElement("li"),
      b = document.createElement("b"),
      e = document.createElement("span"),
      p = document.createElement("i");
    b.textContent = NOM[j.ci];
    b.style.color = j.color;
    e.textContent = "★".repeat(j.juez.estrellas) + "☆".repeat(5 - j.juez.estrellas);
    e.setAttribute("aria-label", j.juez.estrellas + " de 5 estrellas");
    p.textContent = j.juez.puntos.toLocaleString("es-MX") + " puntos";
    li.append(b, e, p);
    q.append(li);
  }
  $("titulo").textContent = fin.T?.length ? (fin.T.length > 1 ? "¡Qué bailazo!" : "¡Bien bailado!") : "Ahora te toca a ti";
  $("bOtra").textContent = fin.ver ? "Bailar con la cámara" : "Otra vez";
  setTimeout(() => { if (fin) $("fin").hidden = false; }, 1700);
}
function sale(s) {
  if ($("bGraba").r) $("bGraba").r.stop();
  M?.para();
  cierraCamara();
  modo = "portada";
  fin = null;
  lugar = null;
  $("portada").hidden = false;
  $("fin").hidden = $("mandos").hidden = $("marca").hidden = true;
  reloj = 0;
  if (typeof s === "string") aviso(s, 7);
}
for (const b of document.querySelectorAll("[data-c]")) b.onclick = () => {
  cual = b.dataset.c;
  for (const q of document.querySelectorAll("[data-c]")) q.setAttribute("aria-pressed", q.dataset.c === cual);
};
$("bCam").onclick = () => empieza("baila");
$("bVer").onclick = () => empieza("ver");
$("bImita").onclick = () => empieza("imita");
$("bSale").onclick = () => sale();
$("bMenu").onclick = () => sale();
$("bOtra").onclick = () => empieza(modo === "ver" ? "baila" : modo);
$("bSon").onclick = (e) => {
  son = !son;
  e.currentTarget.setAttribute("aria-pressed", son);
  M.sal.gain.setTargetAtTime(son ? 0.68 : 0.0001, A.currentTime, 0.05);
};
$("bGraba").onclick = () => {
  const b = $("bGraba");
  if (b.r) return b.r.stop();
  if (!window.MediaRecorder || !L.captureStream) return aviso("Este navegador no puede grabar.", 3);
  const s = L.captureStream(30);
  salida.stream.getAudioTracks().forEach((q) => s.addTrack(q));
  const tipo = ["video/mp4;codecs=avc1.42E01F,mp4a.40.2", "video/mp4", "video/webm;codecs=vp9,opus", "video/webm"].find((q) => MediaRecorder.isTypeSupported(q)),
    P = [];
  let r;
  try {
    r = new MediaRecorder(s, { mimeType: tipo, videoBitsPerSecond: 4.5e6, audioBitsPerSecond: 128000 });
  } catch { return aviso("Este navegador no puede grabar.", 3); }
  b.r = r;
  let n = 30;
  b.classList.add("rec");
  b.textContent = "Parar (30)";
  const k = setInterval(() => {
    b.textContent = `Parar (${--n})`;
    if (n <= 0 && r.state !== "inactive") r.stop();
  }, 1000);
  r.ondataavailable = (e) => e.data.size && P.push(e.data);
  r.onstop = () => {
    clearInterval(k);
    b.r = null;
    b.classList.remove("rec");
    b.textContent = "Grabar 30 s";
    const q = new Blob(P, { type: tipo.split(";")[0] });
    window.__b.grabado = q;
    if (!q.size) return aviso("No salió el video. Prueba otra vez.", 4);
    const u = URL.createObjectURL(q), a = document.createElement("a");
    a.href = u;
    a.download = "baila-con-lupe." + (tipo.includes("mp4") ? "mp4" : "webm");
    a.click();
    setTimeout(() => URL.revokeObjectURL(u), 60000);
    aviso("Tu video quedó en Descargas.", 4);
  };
  r.start(500);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden && (baila() || modo === "imita") && !fin) { A?.suspend(); } else if (!document.hidden) A?.resume();
});
window.__b = {
  get modo() { return modo; }, get beat() { return beat; }, get J() { return J; }, get M() { return M; }, get V() { return V; }, get fin() { return fin; }, get luces() { return luces; }, get ms() {
    return { cuadro: +msD.toFixed(1), lector: +V.ms.toFixed(1), vigia: +(V.msV || 0).toFixed(1), lectores: V.S.length, lecturas: V.lecturas, grano, cal: +cal.toFixed(2) };
  }, salta(b) {
    M.t0 -= (b - M.tiempo()) * M.neg;
    M.k = Math.ceil(M.tiempo() * 4) + 1;
  },
  /* Para pruebas: mete personas de mentira que bailan de verdad, pasando por el mismo camino que la cámara */
  finge(xs, error = [0, 0, 0, 0], piernas = true) {
    flujo = { getTracks: () => [] };
    V.mira = () => { };
    let n = 0;
    clearInterval(this.f);
    this.f = setInterval(() => {
      const Q = xs.map((x, i) => {
        const B = cuerpo(error[i] === 9 ? pose("espera", 0) : modo === "imita" ? ahora("salta", 8 + ((t * 1.7) % 100)) : ahora(cual, Math.max(0, beat - 0.1 - error[i])));
        return B.map((p, m) => ({ x: 1 - (x + (p[0] * 0.3) / (4 / 3)), y: 0.97 - p[2] * 0.3, v: !piernas && m > 24 ? 0.1 : 0.95 }));
      });
      V.todos(Q, 1 / 15, Q.map((P, i) => cuerpo(modo === "imita" ? ahora("salta", 8 + ((t * 1.7) % 100)) : pose("espera", 0)).map((p) => ({ x: -p[0], y: -p[2] + 0.9, z: p[1] }))));
      n++;
    }, 66);
  }
};
mide();
try {
  esc = new Escenario(T3, { ligero: tel, radio: 4 });
  lupe = await Figura.carga(esc, "lupe-l.fig");
  $("bCam").disabled = $("bVer").disabled = $("bImita").disabled = false;
  $("bCam").textContent = "Bailar con la cámara";
} catch (e) {
  console.error(String(e));
  $("bCam").textContent = "Lupe no pudo cargar";
  aviso("No se pudo cargar a Lupe. Recarga la página o usa otro navegador.", 60);
}
