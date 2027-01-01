/* Lee uno o varios cuerpos en un hilo aparte: la música y el dibujo nunca lo esperan. Usa el procesador. */
self.importScripts = (...U) => {
  for (const u of U) {
    const x = new XMLHttpRequest();
    x.open("GET", u, false);
    x.send();
    if (x.status >= 400) throw new Error("No cargó " + u);
    (0, eval)(x.responseText);
  }
};
let L;
onmessage = async ({ data: q }) => {
  try {
    if (q.abre) {
      const M = await import(q.abre + "/vision.js"), F = await M.FilesetResolver.forVisionTasks(q.abre + "/wasm");
      L = await M.PoseLandmarker.createFromOptions(F, { baseOptions: { modelAssetPath: q.abre + "/pose_landmarker_lite.task", delegate: "CPU" }, runningMode: "VIDEO", numPoses: q.n || 4, minPoseDetectionConfidence: 0.4, minPosePresenceConfidence: 0.4, minTrackingConfidence: 0.4 });
      postMessage({ listo: 1 });
      return;
    }
    const t = performance.now(), r = L.detectForVideo(q.img, q.t);
    postMessage({ P: r.landmarks.map((p) => p.map((k) => ({ x: k.x, y: k.y, v: k.visibility }))), W: q.m ? r.worldLandmarks.map((p) => p.map((k) => ({ x: k.x, y: k.y, z: k.z }))) : null, t: q.t, ms: performance.now() - t });
  } catch (e) { postMessage({ error: String(e) }); }
};
