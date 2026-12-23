// 공통 도구: 난수, 노이즈, 공유 유니폼, 재질 패치, 지오메트리 병합
import * as T from 'three';

export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

const PERM = (() => { const r = rng(7), a = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = r() * (i + 1) | 0;[a[i], a[j]] = [a[j], a[i]]; } return Uint8Array.from([...a, ...a]); })();
const VAL = (() => { const r = rng(99); return Float32Array.from({ length: 256 }, r); })();
// 주기 p 로 반복되는 값 노이즈 (0..1)
export function vnoise(x, y, p = 256) {
  const xi = Math.floor(x), yi = Math.floor(y); let fx = x - xi, fy = y - yi;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const m = v => ((v % p) + p) % p & 255, X = m(xi), X1 = m(xi + 1), Y = m(yi), Y1 = m(yi + 1);
  const a = VAL[PERM[X + PERM[Y]]], b = VAL[PERM[X1 + PERM[Y]]], c = VAL[PERM[X + PERM[Y1]]], d = VAL[PERM[X1 + PERM[Y1]]];
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}
export function fbm(x, y, o = 4, p = 256) { let s = 0, a = .5, n = 0; for (let i = 0; i < o; i++) { s += a * vnoise(x, y, p); n += a; a *= .5; x *= 2; y *= 2; p *= 2; } return s / n; }

const V3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export { V3 };

// ---- 모든 재질이 함께 쓰는 값 ----
export const U = {
  uTime: { value: 0 }, uCam: { value: V3() }, uC: { value: new T.Vector2() },
  uSunDir: { value: V3(0, 1, 0) }, uL: { value: V3(0, 1, 0) },
  uZen: { value: new T.Color() }, uHor: { value: new T.Color() }, uGlow: { value: new T.Color() },
  uFog: { value: .004 }, uNight: { value: 0 }, uWind: { value: 1 },
};

export const SKY = /*glsl*/`
uniform vec3 uZen,uHor,uGlow,uSunDir,uCam,uL; uniform float uFog,uNight,uTime,uWind;
vec3 skyBase(vec3 r){
  float h=max(r.y,0.);
  vec3 c=mix(uHor,uZen,1.-exp(-h*3.4));
  float s=max(dot(r,uSunDir),0.);
  return c+uGlow*(pow(s,4.)*.30*exp(-h*2.6)+pow(s,28.)*.35);
}
vec3 fogged(vec3 c,vec3 p){
  vec3 d=p-uCam; float l=length(d); d/=max(l,.001);
  const float k=.022; float y=d.y*k; if(abs(y)<1e-5)y=1e-5;
  float a=exp(-max(uCam.y,-2.)*k)*(1.-exp(-clamp(l*y,-20.,20.)))/y;
  float f=1.-exp(-uFog*a-l*.00022);
  return mix(c,skyBase(normalize(vec3(d.x,max(d.y,0.)*.4+.015,d.z))),clamp(f,0.,1.));
}`;

let KEY = 0;
// three 내장 재질에 안개·바람·색 변화를 끼워 넣는다
export function patch(mat, o = {}) {
  const key = 'v' + (KEY++);
  mat.fog = false;
  mat.customProgramCacheKey = () => key;
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, o.uniforms || {});
    s.vertexShader = s.vertexShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vWp;\n${o.vPars || ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n${o.vNormal || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${o.vBegin || ''}`)
      .replace('#include <fog_vertex>', `{vec4 q=vec4(transformed,1.);
#ifdef USE_INSTANCING
q=instanceMatrix*q;
#endif
vWp=(modelMatrix*q).xyz;}`);
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vWp;\n${SKY}\n${o.fPars || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${o.fColor || ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${o.fRough || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${o.fNormal || ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${o.fEmis || ''}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${o.fLight || ''}`)
      .replace('#include <opaque_fragment>', `${o.reflect ? `{vec3 I=normalize(vWp-uCam);vec3 Nw=normalize((vec4(normal,0.)*viewMatrix).xyz);vec3 R=reflect(I,Nw);
float F=${o.f0 || '.05'}+(1.-${o.f0 || '.05'})*pow(1.-max(dot(-I,Nw),0.),5.);outgoingLight+=skyBase(R)*F*${o.reflect}*smoothstep(-.25,.2,R.y);}` : ''}
outgoingLight=fogged(outgoingLight,vWp);\n#include <opaque_fragment>`)
      .replace('#include <fog_fragment>', '');
  };
  return mat;
}
export const FNOISE = /*glsl*/`uniform sampler2D uNoise;`;

// ---- 지오메트리 ----
export function M(x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) {
  return new T.Matrix4().compose(V3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz, 'YXZ')), V3(sx, sy, sz));
}
let uvr = rng(5);
export function box(w, h, d, s = 2) { // uv 는 미터 / s
  const g = new T.BoxGeometry(w, h, d), u = g.attributes.uv, D = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]], ox = uvr(), oy = uvr();
  for (let i = 0; i < 24; i++) { const f = D[i >> 2]; u.setXY(i, u.getX(i) * f[0] / s + ox, u.getY(i) * f[1] / s + oy); }
  return g;
}
export function cyl(a, b, h, seg = 12, open = false) { const g = new T.CylinderGeometry(a, b, h, seg, 1, open), u = g.attributes.uv, c = Math.PI * (a + b); for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * Math.max(1, Math.round(c / 2)), u.getY(i) * h / 2); return g; }
export const ball = (r, a = 12, b = 9) => new T.SphereGeometry(r, a, b);
export const lathe = (pts, seg = 16) => new T.LatheGeometry(pts.map(p => new T.Vector2(p[0], p[1])), seg);

// 점열을 따라가는 관 (굵기 변화 가능)
export function tube(pts, rad, seg = 6, uvS = 1) {
  const pos = [], nor = [], uv = [], idx = []; let up = V3(.13, .2, 1).normalize(), len = 0;
  for (let i = 0; i < pts.length; i++) {
    const t = V3().subVectors(pts[Math.min(i + 1, pts.length - 1)], pts[Math.max(i - 1, 0)]).normalize();
    const a = V3().crossVectors(t, up).normalize(), b = V3().crossVectors(a, t); up = b.clone();
    if (i) len += pts[i].distanceTo(pts[i - 1]);
    const r = typeof rad === 'number' ? rad : rad[i];
    for (let j = 0; j <= seg; j++) {
      const q = j / seg * Math.PI * 2, n = a.clone().multiplyScalar(Math.cos(q)).addScaledVector(b, Math.sin(q));
      pos.push(pts[i].x + n.x * r, pts[i].y + n.y * r, pts[i].z + n.z * r); nor.push(n.x, n.y, n.z); uv.push(j / seg * uvS, len / 2);
      if (i && j) { const k = i * (seg + 1) + j; idx.push(k - seg - 2, k - 1, k, k - seg - 2, k, k - seg - 1); }
    }
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return g;
}
// 자리가 같은 꼭짓점을 합쳐 매끈하게
export function weld(g, uvS = .5) {
  const P = g.attributes.position, I = g.index, n = I ? I.count : P.count, map = new Map(), p = [], uv = [], ix = [];
  for (let i = 0; i < n; i++) { const j = I ? I.getX(i) : i, k = [P.getX(j), P.getY(j), P.getZ(j)].map(v => Math.round(v * 1e4)).join(); let q = map.get(k); if (q === undefined) { q = p.length / 3; map.set(k, q); p.push(P.getX(j), P.getY(j), P.getZ(j)); uv.push((P.getX(j) + P.getZ(j) * .6) * uvS, (P.getY(j) + P.getZ(j) * .5) * uvS); } ix.push(q); }
  const o = new T.BufferGeometry(); o.setAttribute('position', new T.Float32BufferAttribute(p, 3)); o.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); o.setIndex(ix); o.computeVertexNormals(); return o;
}
// (u,v)->Vector3 곡면
export function surf(fn, nu, nv, su = 1, sv = 1) {
  const pos = [], uv = [], idx = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const p = fn(i / nu, j / nv); pos.push(p.x, p.y, p.z); uv.push(i / nu * su, j / nv * sv); if (i && j) { const k = j * (nu + 1) + i; idx.push(k - nu - 2, k - 1, k, k - nu - 2, k, k - nu - 1); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

const C = new T.Color(), v = V3(), nm = new T.Matrix3();
// 재질별로 모아 한 번에 그리는 조립 상자
export class Kit {
  constructor() { this.b = {}; this.m = [new T.Matrix4()]; this.solids = []; this.floors = []; }
  get top() { return this.m[this.m.length - 1]; }
  in(m, fn) { this.m.push(this.top.clone().multiply(m)); fn(this); this.m.pop(); return this; }
  add(key, g, m, col = 0xffffff, shade) {
    const k = this.b[key] ??= { p: [], n: [], u: [], c: [], i: [] }, W = m ? this.top.clone().multiply(m) : this.top, base = k.p.length / 3;
    nm.getNormalMatrix(W); C.set(col);
    const P = g.attributes.position, N = g.attributes.normal, Q = g.attributes.uv, K = g.attributes.color;
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i); const f = shade ? shade(v) : 1; v.applyMatrix4(W); k.p.push(v.x, v.y, v.z);
      v.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); k.n.push(v.x, v.y, v.z);
      k.u.push(Q ? Q.getX(i) : 0, Q ? Q.getY(i) : 0);
      K ? k.c.push(C.r * f * K.getX(i), C.g * f * K.getY(i), C.b * f * K.getZ(i)) : k.c.push(C.r * f, C.g * f, C.b * f);
    }
    const flip = W.determinant() < 0, I = g.index;
    const n = I ? I.count : P.count, at = q => base + (I ? I.getX(q) : q);
    for (let i = 0; i < n; i += 3) flip ? k.i.push(at(i), at(i + 2), at(i + 1)) : k.i.push(at(i), at(i + 1), at(i + 2));
    return this;
  }
  box(key, w, h, d, x, y, z, col, ry = 0, rx = 0, rz = 0) { return this.add(key, box(w, h, d), M(x, y, z, rx, ry, rz), col); }
  world(x, y, z) { return V3(x, y, z).applyMatrix4(this.top); }
  yaw() { const e = this.top.elements; return Math.atan2(-e[2], e[0]); }
  // 충돌 상자 / 발판 (로컬 좌표)
  solid(x, z, w, d, ry = 0) { const p = this.world(x, 0, z); this.solids.push({ x: p.x, z: p.z, hx: w / 2, hz: d / 2, a: this.yaw() + ry }); return this; }
  round(x, z, r) { const p = this.world(x, 0, z); this.solids.push({ x: p.x, z: p.z, r }); return this; }
  floor(x, y, z, w, d) { const p = this.world(x, y, z); this.floors.push({ x: p.x, z: p.z, y: p.y, hx: w / 2, hz: d / 2, a: this.yaw() }); return this; }
  geo(key) { const k = this.b[key], g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(k.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(k.n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(k.u, 2)); g.setAttribute('color', new T.Float32BufferAttribute(k.c, 3)); g.setIndex(k.i); return g; }
  flush(scene, mats, noShadow = []) {
    for (const key in this.b) { if (!mats[key]) throw Error('재질 없음 ' + key); const m = new T.Mesh(this.geo(key), mats[key]); m.name = key; m.castShadow = !noShadow.includes(key); m.receiveShadow = true; scene.add(m); }
  }
}
