// node prueba2.mjs : reglas del baile con pasos
import { PASOS, BAILES, pose, cuerpo, ahora, claves, donde, largo, Juez, LARGO, ENTRA } from "../web/pasos.js";
let malas = 0;
const di = (o, s) => {
  if (!o) malas++;
  console.log(o ? "BIEN" : "MAL ", s);
};
let se = 11;
const az = () => (se = (se * 16807) % 2147483647) / 2147483647 - 0.5;
const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
for (const b in BAILES) {
  let peor = 0, pies = 9, ant = null, roto = 0;
  const dt = 1 / 24;
  for (let t = 0; t < largo(b); t += dt) {
    const M = cuerpo(ahora(b, t));
    if (M.flat().some((v) => !isFinite(v))) roto++;
    if (Math.abs(d(M[11], M[13]) - LARGO.brazo) > 0.02 || Math.abs(d(M[25], M[27]) - LARGO.espi) > 0.02) roto++;
    pies = Math.min(pies, M[27][2], M[28][2]);
    if (ant) for (const i of [15, 16, 27, 28, 0]) peor = Math.max(peor, d(M[i], ant[i]));
    ant = M;
  }
  di(!roto, b + ": huesos completos en toda la canción");
  di(peor < 0.19, b + ": sin saltos, lo más rápido son " + (peor * 100).toFixed(1) + " cm en 1/24 de tiempo");
  di(pies > 0.02, b + ": ningún pie bajo el piso");
  di(BAILES[b].every((p) => PASOS[p]), b + ": todos los pasos existen");
}
const ver = (M, cam = 1) => M.map((p) => ({ x: p[0] * cam + 2 + az() * 0.02, y: 2 - p[2] * cam + az() * 0.02, v: 1 }));
const baila = (b, f, fps = 15) => {
  const j = new Juez();
  for (let t = 0; t < largo(b); t += 1.7 / fps) {
    const P = f(t);
    if (P) j.ve(t, P);
    j.paso(b, t);
  }
  return j;
};
for (const b in BAILES) {
  const bien = baila(b, (t) => ver(cuerpo(ahora(b, Math.max(0, t - 0.22))))),
    quieto = baila(b, () => ver(cuerpo({ ...pose("espera", 0), re: 0 }))),
    alto = baila(b, () => ver(cuerpo({ ...pose("aplaude", 1), re: 0 }))),
    otro = baila(b, (t) => ver(cuerpo(ahora(b === "neon" ? "cumbia" : "neon", t)))),
    tarde = baila(b, (t) => ver(cuerpo(ahora(b, Math.max(0, t - 1))))),
    lejos = baila(b, (t) => ver(cuerpo(ahora(b, Math.max(0, t - 0.15))), 0.3).map((p, i) => ({ ...p, v: i > 22 ? 0.1 : 1 })), 12);
  const s = (j) => (j.parte * 100).toFixed(0) + "% " + j.estrellas + "★";
  di(bien.estrellas === 5, b + ": quien lo baila bien, " + s(bien));
  di(quieto.parte < 0.15, b + ": quieto, " + s(quieto));
  di(alto.parte < 0.25, b + ": brazos arriba sin moverse, " + s(alto));
  di(otro.estrellas <= 2, b + ": bailando otra cosa, " + s(otro));
  di(tarde.parte < bien.parte - 0.25, b + ": un tiempo tarde, " + s(tarde));
  di(lejos.estrellas >= 4, b + ": lejos y sin piernas a la vista, " + s(lejos));
}
console.log("largos", Object.keys(BAILES).map((b) => b + " " + largo(b) + " tiempos").join(", "));
console.log("RESULTADO", malas, "malas");
