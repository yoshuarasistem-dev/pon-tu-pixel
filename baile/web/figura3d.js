/* Motor chico para los personajes reales: esqueleto, luz de estudio, sombra propia y piso. WebGL2, sin librerías.
   Convención: Z arriba, el personaje mira hacia -Y, +X queda a la derecha de la pantalla. */
export const V = {
  r: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  s: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  k: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  p: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  x: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  l: (a) => Math.hypot(...a),
  n: (a) => {
    const l = Math.hypot(...a) || 1;
    return [a[0] / l, a[1] / l, a[2] / l];
  },
  m: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]
};
// matrices de giro 3×3 por renglones
export const G = {
  I: [1, 0, 0, 0, 1, 0, 0, 0, 1],
  por: (a, b) => {
    const r = new Array(9);
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j];
    return r;
  },
  T: (a) => [a[0], a[3], a[6], a[1], a[4], a[7], a[2], a[5], a[8]],
  v: (a, v) => [a[0] * v[0] + a[1] * v[1] + a[2] * v[2], a[3] * v[0] + a[4] * v[1] + a[5] * v[2], a[6] * v[0] + a[7] * v[1] + a[8] * v[2]],
  eje: (u, g) => {
    const [x, y, z] = V.n(u), a = (g * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), t = 1 - c;
    return [t * x * x + c, t * x * y - s * z, t * x * z + s * y, t * x * y + s * z, t * y * y + c, t * y * z - s * x, t * x * z - s * y, t * y * z + s * x, t * z * z + c];
  },
  xyz: (x, y, z) => G.por(G.eje([0, 0, 1], z), G.por(G.eje([0, 1, 0], y), G.eje([1, 0, 0], x))),
  de: (a, b) => {
    a = V.n(a);
    b = V.n(b);
    const c = V.p(a, b), e = V.x(a, b), s = V.l(e);
    return s < 1e-6 ? (c > 0 ? G.I : G.eje([0, 0, 1], 180)) : G.eje(e, (Math.atan2(s, c) * 180) / Math.PI);
  },
};
export class Figura {
  static async carga(esc, url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error("No se pudo cargar " + url);
    return Figura.de(esc, await r.arrayBuffer());
  }
  static de(esc, b) {
    const n = new Uint32Array(b, 0, 1)[0], c = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n)));
    return new Figura(esc, c, b, 4 + n);
  }
  constructor(esc, cab, buf, ini) {
    this.cab = cab;
    this.H = cab.huesos;
    this.id = Object.fromEntries(this.H.map((h, i) => [h.n, i]));
    const g = esc.gl, nV = cab.vertices * 32;
    this.vao = g.createVertexArray();
    g.bindVertexArray(this.vao);
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
    g.bufferData(g.ARRAY_BUFFER, new Uint8Array(buf, ini, nV), g.STATIC_DRAW);
    [[3, g.FLOAT, false, 0], [4, g.BYTE, true, 12], [4, g.UNSIGNED_BYTE, true, 16], [4, g.UNSIGNED_BYTE, true, 20]].forEach(([n, t, z, o], i) => {
      g.enableVertexAttribArray(i);
      g.vertexAttribPointer(i, n, t, z, 32, o);
    });
    g.enableVertexAttribArray(4);
    g.vertexAttribIPointer(4, 4, g.UNSIGNED_BYTE, 32, 24);
    g.enableVertexAttribArray(5);
    g.vertexAttribPointer(5, 4, g.UNSIGNED_BYTE, true, 32, 28);
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer());
    g.bufferData(g.ELEMENT_ARRAY_BUFFER, new Uint8Array(buf, ini + nV, (cab.opacos + cab.claros) * 4), g.STATIC_DRAW);
    g.bindVertexArray(null);
    this.giros = {};
    this.mueve = {};
    this.pos = [0, 0, 0];
    this.giro = 0;
    this.esc = 1;
    this.tinte = [1, 1, 1, 0];
    this.mat = new Float32Array(48 * 12);
    this.R = [];
    this.D = [];
    this.resuelve();
  }
  /* giros: {hueso: matriz 3×3 en ejes del personaje}. Se resuelve en orden: el papá siempre va antes. */
  uno(i) {
    const h = this.H[i],
      P = h.p < 0 ? G.I : this.R[h.p],
      pd = h.p < 0 ? [0, 0, 0] : this.D[h.p],
      r = this.giros[h.n],
      mv = this.mueve[h.n];
    this.R[i] = r ? G.por(P, r) : P;
    const c = V.s(G.v(P, mv ? V.s(h.h, mv) : h.h), pd);
    this.D[i] = V.r(c, G.v(this.R[i], h.h));
  }
  resuelve() {
    for (let i = 0; i < this.H.length; i++) this.uno(i);
    return this;
  }
  punto(n, p) {
    const i = this.id[n];
    return V.s(G.v(this.R[i], p || this.H[i].h), this.D[i]);
  }
  alMundo(p) {
    const a = (this.giro * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
    return [this.pos[0] + this.esc * (p[0] * c - p[1] * s), this.pos[1] + this.esc * (p[0] * s + p[1] * c), this.pos[2] + this.esc * p[2]];
  }
  /* Dobla dos huesos para que la punta «fin» (en reposo) llegue a «meta». «codo» = hacia dónde se dobla. */
  alcanza(a, b, fin, meta, codo) {
    const ia = this.id[a], ib = this.id[b];
    delete this.giros[a];
    delete this.giros[b];
    this.uno(ia);
    const A = this.punto(a), ha = this.H[ia].h, hb = this.H[ib].h, l1 = V.l(V.r(hb, ha)), l2 = V.l(V.r(fin, hb));
    let d = V.r(meta, A), L = Math.min(l1 + l2 - 0.004, Math.max(Math.abs(l1 - l2) + 0.05, V.l(d)));
    d = V.n(d);
    const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L),
      y = Math.sqrt(Math.max(0, l1 * l1 - x * x)),
      q = V.n(V.r(codo, V.k(d, V.p(codo, d)))),
      E = V.s(V.k(d, x), V.k(q, y)),
      F = V.k(d, L);
    const P = this.R[this.H[ia].p];
    this.giros[a] = G.de(V.r(hb, ha), G.v(G.T(P), E));
    this.uno(ia);
    this.giros[b] = G.de(V.r(fin, hb), G.v(G.T(this.R[this.H[ib].p]), V.r(F, E)));
    this.uno(ib);
  }
  derecho(n) {
    const h = this.H[this.id[n]];
    this.giros[n] = G.T(this.R[h.p]);
    this.uno(this.id[n]);
  }   // hueso que no se inclina con su papá
  sube() {
    this.H.forEach((h, i) => {
      const R = this.R[i], D = this.D[i], o = i * 12;
      this.mat.set([R[0], R[1], R[2], D[0], R[3], R[4], R[5], D[1], R[6], R[7], R[8], D[2]], o);
    });
    return this.mat;
  }
}
const VS = `#version 300 es
precision highp float;layout(location=0) in vec3 p;layout(location=1) in vec4 n;layout(location=2) in vec4 c;layout(location=3) in vec4 m;layout(location=4) in uvec4 b;layout(location=5) in vec4 w;
uniform vec4 H[144];uniform mat4 VP,LP;uniform vec4 T;uniform float E;out vec3 P,N,Q;out vec4 C,M,S;out float Sh;
void main(){vec4 a=vec4(0),d=a,e=a;for(int i=0;i<4;i++){int k=int(b[i])*3;a+=H[k]*w[i];d+=H[k+1]*w[i];e+=H[k+2]*w[i];}vec4 q=vec4(p,1);vec3 r=vec3(dot(a,q),dot(d,q),dot(e,q)),s=vec3(dot(a.xyz,n.xyz),dot(d.xyz,n.xyz),dot(e.xyz,n.xyz));float x=cos(T.w),y=sin(T.w);mat3 z=mat3(x,y,0,-y,x,0,0,0,1);P=z*r*E+T.xyz;N=z*s;Q=p;C=c;M=m;Sh=n.w;S=LP*vec4(P,1);gl_Position=VP*vec4(P,1);}`;
const COMUN = `float som(vec4 S,float b){vec3 q=S.xyz/S.w*.5+.5;if(q.x<.01||q.y<.01||q.x>.99||q.y>.99||q.z>.999)return 1.;float s=0.;for(int i=-NS;i<=NS;i++)for(int j=-NS;j<=NS;j++)s+=texture(SM,vec3(q.xy+vec2(i,j)*1.1/TS,q.z-b));return s/float((2*NS+1)*(2*NS+1));}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}`;
const FS = `#version 300 es
precision highp float;precision highp sampler2DShadow;in vec3 P,N,Q;in vec4 C,M,S;in float Sh;uniform vec3 O,L1,K1,L2,K2,L3,K3,A1,A2;uniform vec4 U;uniform float EM,RX;uniform sampler2DShadow SM;out vec4 F;${COMUN}
float h(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float no(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 luz(vec3 l,vec3 k,vec3 n,vec3 v,vec3 b,vec3 f0,float r,float wr){float nl=dot(n,l),d=clamp((nl+wr)/(1.+wr),0.,1.);vec3 hh=normalize(l+v);float nh=max(dot(n,hh),0.),a=r*r,a2=a*a,q=nh*nh*(a2-1.)+1.,D=a2/(3.1416*q*q),nv=max(dot(n,v),.02),g=.25/max(.05,mix(1.,nv*max(nl,.02),1.-a*.5));vec3 fr=f0+(1.-f0)*pow(1.-max(dot(hh,v),0.),5.);return k*(b*d+fr*min(D*g,30.)*max(nl,0.));}
void main(){vec3 n=normalize(N),v=normalize(O-P);if(RX>0.){float f=pow(1.-abs(dot(n,v)),1.6);F=vec4(vec3(.16,.62,.9)*(f*.75+.05),0);return;}if(dot(n,v)<-.15&&C.a>.9)n=-n;if(TELA&&M.r>.65){vec3 q=Q*46.;float e=.35,o=no(q);n=normalize(n-vec3(no(q+vec3(e,0,0))-o,no(q+vec3(0,e,0))-o,no(q+vec3(0,0,e))-o)*.28);}
vec3 b=pow(C.rgb,vec3(2.2));float r=clamp(M.r,.12,1.),me=M.g,ao=clamp(M.a*1.9,0.,1.);ao=mix(.25,1.,ao);vec3 f0=mix(vec3(.04),b,me),di=b*(1.-me);float s=som(S,.0012+.002*(1.-max(dot(n,L1),0.)));
vec3 c=luz(L1,K1*mix(.12,1.,s),n,v,di,f0,r,.12)+luz(L2,K2,n,v,di,f0,r,.0)+luz(L3,K3,n,v,di,f0,r,.0);vec3 R=reflect(-v,n);float fz=pow(1.-max(dot(n,v),0.),4.);vec3 am=mix(A2,A1,n.z*.5+.5),re=mix(A2,A1*2.2,smoothstep(-.3,.7,R.z))*(1.-r*.75);c+=(am*di+re*(f0+(1.-f0)*fz*(1.-r)))*ao+Sh*fz*b*A1*1.4*ao;
c+=b*M.b*EM;c=mix(c,U.rgb,U.a);F=vec4(aces(c),1);F.rgb=pow(F.rgb,vec3(1./2.2));F*=vec4(vec3(C.a),C.a);if(C.a<.4&&C.a>.15){float sp=pow(max(dot(n,normalize(L1+v)),0.),60.);F=vec4(F.rgb+vec3(.5)*(sp+fz),min(1.,C.a+sp+fz));}if(C.a<.03)discard;}`;
const PV = `#version 300 es
precision highp float;layout(location=0) in vec2 p;uniform mat4 VP,LP;uniform float RA;out vec3 P;out vec4 S;void main(){P=vec3(p*RA,0);S=LP*vec4(P,1);gl_Position=VP*vec4(P,1);}`;
const PF = `#version 300 es
precision highp float;precision highp sampler2DShadow;in vec3 P;in vec4 S;uniform vec3 O,K1,A1,A2,B;uniform float RA,PU,SO;uniform sampler2DShadow SM;out vec4 F;${COMUN}
void main(){float d=length(P.xy);float s=som(S,.002);vec3 c=B*(K1*mix(.15,1.,s)*.55+A1);float j=0.;for(int i=1;i<5;i++){float x=abs(d-float(i)*.95);j+=smoothstep(.035,.0,x)*(.6+PU)+smoothstep(.35,.0,x)*.10*(.4+PU);}c+=j*vec3(.12,.62,1.)*(.5+.5*s);c+=smoothstep(1.,.2,d/RA)*A1*.2;if(SO>0.){float z=(1.-s)*.62*smoothstep(1.,.7,d/RA);F=vec4(0,0,.01,z);return;}float a=smoothstep(1.,.55,d/RA);F=vec4(pow(aces(c),vec3(1./2.2))*a,a);}`;
export class Escenario {
  constructor(cv, op = {}) {
    this.lig = !!op.ligero;
    const TS = (this.TS = this.lig ? 1024 : 2048),
      DEF = `\n#define NS ${this.lig ? 1 : 2}\n#define TS ${TS}.\n#define TELA ${!this.lig}\n`;
    const g = (this.gl = cv.getContext("webgl2", { alpha: true, antialias: true, premultipliedAlpha: true, powerPreference: "high-performance" }));
    if (!g) throw new Error("Este navegador no tiene WebGL 2");
    this.cv = cv;
    this.luz = Object.assign({ L1: [-0.55, -0.75, 1.05], K1: [1.75, 1.5, 1.2], L2: [0.9, 0.75, 0.55], K2: [0.4, 1.4, 2.6], L3: [-0.95, 0.7, 0.35], K3: [2.3, 1.05, 0.3], A1: [0.2, 0.25, 0.42], A2: [0.07, 0.065, 0.12], B: [0.05, 0.065, 0.15] }, op.luz);
    this.radio = op.radio || 5;
    this.pulso = 0;
    const pr = (v, f) => {
      const p = g.createProgram();
      for (const [t, s] of [[g.VERTEX_SHADER, v], [g.FRAGMENT_SHADER, f]]) {
        const o = g.createShader(t);
        g.shaderSource(o, s.replace("\n", DEF));
        g.compileShader(o);
        if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(o));
        g.attachShader(p, o);
      }
      g.linkProgram(p);
      if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p));
      const u = {}, n = g.getProgramParameter(p, g.ACTIVE_UNIFORMS);
      for (let i = 0; i < n; i++) {
        const a = g.getActiveUniform(p, i).name.replace("[0]", "");
        u[a] = g.getUniformLocation(p, a);
      }
      return { p, u };
    };
    this.figP = pr(VS, FS);
    this.somP = pr(VS, "#version 300 es\nprecision highp float;in vec4 C;out vec4 F;void main(){if(C.a<.5)discard;F=vec4(1);}");
    this.pisP = pr(PV, PF);
    this.sm = g.createTexture();
    g.bindTexture(g.TEXTURE_2D, this.sm);
    g.texStorage2D(g.TEXTURE_2D, 1, g.DEPTH_COMPONENT24, TS, TS);
    for (const [k, v] of [[g.TEXTURE_COMPARE_MODE, g.COMPARE_REF_TO_TEXTURE], [g.TEXTURE_COMPARE_FUNC, g.LEQUAL], [g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v);
    this.fb = g.createFramebuffer();
    g.bindFramebuffer(g.FRAMEBUFFER, this.fb);
    g.framebufferTexture2D(g.FRAMEBUFFER, g.DEPTH_ATTACHMENT, g.TEXTURE_2D, this.sm, 0);
    g.bindFramebuffer(g.FRAMEBUFFER, null);
    this.pv = g.createVertexArray();
    g.bindVertexArray(this.pv);
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
    g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), g.STATIC_DRAW);
    g.enableVertexAttribArray(0);
    g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0);
    g.bindVertexArray(null);
    this.ojo = [0, -8.6, 2.1];
    this.mira = [0, 0, 1.75];
    this.fov = 28;
  }
  camara() {
    const a = this.cv.width / this.cv.height,
      n = 0.3,
      f = 60,
      t = 1 / Math.tan((this.fov * Math.PI) / 360),
      z = V.n(V.r(this.ojo, this.mira)),
      x = V.n(V.x([0, 0, 1], z)),
      y = V.x(z, x),
      v = [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -V.p(x, this.ojo), -V.p(y, this.ojo), -V.p(z, this.ojo), 1],
      p = [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, (2 * f * n) / (n - f), 0];
    return (this.VP = m4(p, v));
  }
  sombras() {
    const l = V.n(this.luz.L1),
      z = l,
      x = V.n(V.x([0, 0, 1], z)),
      y = V.x(z, x),
      R = this.radio * 0.8,
      c = [0, 0, 1.6],
      e = V.s(c, V.k(l, 9)),
      v = [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -V.p(x, e), -V.p(y, e), -V.p(z, e), 1];
    return m4([1 / R, 0, 0, 0, 0, 1 / R, 0, 0, 0, 0, -2 / 18, 0, 0, 0, -1, 1], v);
  }
  proyecta(p) {
    const m = this.VP, w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
    return [((m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w) * 0.5 + 0.5, 0.5 - ((m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w) * 0.5, w];
  }
  /* Radiografía: se ve a través, brillan las orillas. */
  rayosX(f) {
    const g = this.gl, P = this.figP;
    g.bindFramebuffer(g.FRAMEBUFFER, null);
    g.viewport(0, 0, this.cv.width, this.cv.height);
    g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT);
    g.useProgram(P.p);
    g.uniform1f(P.u.RX, 1);
    g.uniform4fv(P.u.H, f.mat.subarray(0, f.H.length * 12));
    g.uniform4f(P.u.T, ...f.pos, (f.giro * Math.PI) / 180);
    g.uniform1f(P.u.E, f.esc);
    g.disable(g.DEPTH_TEST);
    g.enable(g.BLEND);
    g.blendFunc(g.ONE, g.ONE);
    g.bindVertexArray(f.vao);
    g.drawElements(g.TRIANGLES, f.cab.opacos, g.UNSIGNED_INT, 0);
    g.disable(g.BLEND);
    g.enable(g.DEPTH_TEST);
    g.uniform1f(P.u.RX, 0);
    g.bindVertexArray(null);
  }
  dibuja(F, piso = true) {
    const g = this.gl, VP = this.camara(), LP = this.sombras(), L = this.luz;
    F.forEach((f) => f.sube());
    g.enable(g.DEPTH_TEST);
    g.disable(g.BLEND);
    const pon = (P, f) => {
      g.uniform4fv(P.u.H, f.mat.subarray(0, f.H.length * 12));
      g.uniform4f(P.u.T, ...f.pos, (f.giro * Math.PI) / 180);
      g.uniform1f(P.u.E, f.esc);
      g.bindVertexArray(f.vao);
    };
    g.bindFramebuffer(g.FRAMEBUFFER, this.fb);
    g.viewport(0, 0, this.TS, this.TS);
    g.clear(g.DEPTH_BUFFER_BIT);
    g.useProgram(this.somP.p);
    g.uniformMatrix4fv(this.somP.u.VP, false, LP);
    if (this.somP.u.LP) g.uniformMatrix4fv(this.somP.u.LP, false, LP);
    g.enable(g.POLYGON_OFFSET_FILL);
    g.polygonOffset(1.5, 3);
    for (const f of F) {
      pon(this.somP, f);
      g.drawElements(g.TRIANGLES, f.cab.opacos, g.UNSIGNED_INT, 0);
    }
    g.disable(g.POLYGON_OFFSET_FILL);
    g.bindFramebuffer(g.FRAMEBUFFER, null);
    g.viewport(0, 0, this.cv.width, this.cv.height);
    g.clearColor(0, 0, 0, 0);
    g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT);
    g.activeTexture(g.TEXTURE0);
    g.bindTexture(g.TEXTURE_2D, this.sm);
    const com = (P) => {
      g.useProgram(P.p);
      g.uniformMatrix4fv(P.u.VP, false, VP);
      g.uniformMatrix4fv(P.u.LP, false, LP);
      g.uniform1i(P.u.SM, 0);
      for (const k of ["L1", "L2", "L3"]) P.u[k] && g.uniform3f(P.u[k], ...V.n(L[k]));
      for (const k of ["K1", "K2", "K3", "A1", "A2", "B"]) P.u[k] && g.uniform3f(P.u[k], ...L[k]);
      P.u.O && g.uniform3f(P.u.O, ...this.ojo);
    };
    if (piso) {
      com(this.pisP);
      g.uniform1f(this.pisP.u.RA, this.radio);
      g.uniform1f(this.pisP.u.PU, this.pulso);
      g.uniform1f(this.pisP.u.SO, piso === "sombra" ? 1 : 0);
      g.enable(g.BLEND);
      g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
      g.bindVertexArray(this.pv);
      g.drawArrays(g.TRIANGLE_STRIP, 0, 4);
      g.disable(g.BLEND);
    }
    com(this.figP);
    for (const f of F) {
      pon(this.figP, f);
      g.uniform4f(this.figP.u.U, ...f.tinte);
      g.uniform1f(this.figP.u.EM, f.pantalla ?? 1.1);
      g.drawElements(g.TRIANGLES, f.cab.opacos, g.UNSIGNED_INT, 0);
    }
    g.enable(g.BLEND);
    g.enable(g.CULL_FACE);
    g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
    g.depthMask(false);
    for (const f of F) if (f.cab.claros) {
      pon(this.figP, f);
      g.uniform4f(this.figP.u.U, ...f.tinte);
      g.uniform1f(this.figP.u.EM, 1);
      g.drawElements(g.TRIANGLES, f.cab.claros, g.UNSIGNED_INT, f.cab.opacos * 4);
    }
    g.depthMask(true);
    g.disable(g.CULL_FACE);
    g.disable(g.BLEND);
    g.bindVertexArray(null);
  }
}
function m4(a, b) {
  const r = new Float32Array(16);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    let s = 0;
    for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k];
    r[i * 4 + j] = s;
  }
  return r;
}
/* Gira un hueso para que su punta (en reposo) apunte hacia «dir», en ejes del personaje. */
Figura.prototype.apunta = function(n, fin, dir) {
  const h = this.H[this.id[n]];
  this.giros[n] = G.de(V.r(fin, h.h), G.v(G.T(this.R[h.p]), dir));
  this.uno(this.id[n]);
};
