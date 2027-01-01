// node prueba-vista2.mjs SALIDA compu|tel : fotos, velocidad y errores con bailarines de mentira
import { abre, zz } from "./navega.mjs";
const [S, que = "compu"] = process.argv.slice(2),
  tel = que === "tel",
  n = await abre({ w: tel ? 390 : 1280, h: tel ? 844 : 720, tel, freno: tel ? 4 : 1 }),
  f = k => n.foto(`${S}/lb-${que}-${k}.jpg`),
  ms = async k => console.log(k, JSON.stringify(await n.ev("__b.ms")), "tiempo", (await n.ev("__b.beat")).toFixed(1));
for (let i = 0; i < 60 && await n.ev("document.getElementById('bCam')?.disabled??true"); i++)await zz(200);
await zz(2500);
await f("portada");
await ms("portada");
await n.ev("(document.getElementById('bVer').click(),1)");
for (let i = 0; i < 60 && (await n.ev("__b.modo")) !== "ver"; i++)await zz(150);
await zz(600);
await n.ev("(__b.salta(14.2),1)");
await zz(1400);
await f("ver");
await ms("ver");
await n.ev("(__b.finge([.5]),document.getElementById('bCam').click(),1)");
for (let i = 0; i < 60 && (await n.ev("__b.modo")) !== "baila"; i++)await zz(150);
await zz(500);
await n.ev("(__b.salta(22),1)");
await zz(3300);
await f("uno");
await ms("uno");
await n.ev(`(__b.finge(${tel ? "[.25,.75],[0,1.5]" : "[.14,.38,.62,.86],[0,1,9,0]"}),1)`);
await n.ev("(__b.salta(54.5),1)");
await zz(4300);
await f("varios");
await ms("varios");
await n.ev("(__b.salta(122.5),1)");
await zz(6000);
await f("fin");
console.log("fin", await n.ev("JSON.stringify(__b.J.map(j=>[j.ci,j.juez.puntos,j.juez.estrellas]))"));
console.log("errores:", [...new Set(n.err)].join(" | ").slice(0, 900) || "ninguno");
await n.cierra();
process.exit(0)
