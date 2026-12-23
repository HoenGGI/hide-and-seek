// 마을 배치도와 땅 높이. 단위는 미터, +x 동쪽, +z 남쪽.
import * as T from 'three';
import { fbm, smooth, lerp, clamp } from './util.js';

export const S = 220, N = 353, HALF = S / 2;
const spline = (pts, n) => new T.CatmullRomCurve3(pts.map(p => new T.Vector3(p[0], 0, p[1])), false, 'centripetal').getSpacedPoints(n);
export const ROAD_W = 3.6;
export const ROAD = spline([[62, 109], [36, 107], [18, 101], [10, 88], [8, 72], [5, 55], [2.5, 40], [1, 30], [0, 20], [-1, 5], [1, -9], [0, -19], [-1, -25.5]], 300);
export const STREAM = spline([[-190, 20], [-120, 24], [-80, 30], [-45, 26], [-20, 32], [1, 30], [25, 28], [50, 34], [80, 30], [120, 36], [190, 30]], 420);

// 논밭: [x0,z0,x1,z1,종류]
export const FIELDS = [
  [-41, 43, 0.5, 61, 'rice'], [-41, 64, 3, 84, 'rice'], [-69, 45, -44, 84, 'rice'],
  [9, 42, 34, 58, 'rice'], [37, 44, 68, 60, 'rice'], [18, 63, 58, 86, 'stubble'],
  [35, -3, 68, 19, 'rice'], [-69, -3, -45, 19, 'rice'],
  [-42, 3, -33, 17, 'veg'],
];
export const LOTS = { blue: [7, -4, 29, 15], orange: [-31, -15, -7, 6], hanok: [-16, -51, 14, -27], hall: [9, -26, 31, -11] };
const PADS = [...FIELDS.map(f => [f[0] - .8, f[1] - .8, f[2] + .8, f[3] + .8, 1.6]), ...Object.values(LOTS).map(l => [...l, 4]), [-25, 10, -6, 22, 5], [40, -26, 60, -8, 4]];
export const DIRT = [ // 흙길
  [[-0.5, 9.5], [3, 10], [9, 10.5]], [[-1, 1], [-4, .5], [-9, 0]], [[-1, 14], [-6, 15], [-15, 15.5]], [[1, -8.5], [12, -7.5], [30, -7], [42, -8], [50, -7.5]], [[-1, -25], [-1, -31], [-1, -36]], [[1, -18], [6, -18.5], [11, -18.5]], [[-9, 7], [-20, 8.5], [-32, 9]],
];

const near = (L, x, z) => { let b = 1e9, k = 0; for (let i = 0; i < L.length; i++) { const d = (L[i].x - x) ** 2 + (L[i].z - z) ** 2; if (d < b) { b = d; k = i; } } return [Math.sqrt(b), k]; };
export const streamDist = (x, z) => near(STREAM, x, z)[0];
export const roadDist = (x, z) => near(ROAD, x, z)[0];
export const baseY = z => 3.6 * smooth(20, -48, z);
export function hillAmount(x, z) {
  const w = (fbm(x * .03 + 20, z * .03 + 20, 3) - .5) * 22;
  return Math.hypot(Math.max(Math.abs(x) - 76 + w, 0), Math.max(-z - 55 + w * .4, 0), Math.max(z - 96 + w * .5, 0) * .8);
}
function raw(x, z, sd) {
  const m = hillAmount(x, z), n = fbm(x * .012 + 40, z * .012 + 40, 4);
  const h = (34 * smooth(0, 150, m) + 11 * smooth(0, 40, m)) * (.45 + n * 1.1) * smooth(6, 60, sd);
  return baseY(z) + h + (fbm(x * .09 + 9, z * .09 + 9, 3) - .5) * .5;
}
const rect = (p, x, z) => Math.hypot(Math.max(p[0] - x, 0, x - p[2]), Math.max(p[1] - z, 0, z - p[3]));
for (const p of PADS) p.y = baseY((p[1] + p[3]) / 2);
const roadY = ROAD.map(p => baseY(p.z));

function height(x, z, sd = streamDist(x, z)) {
  let y = raw(x, z, sd);
  if (Math.abs(x) < HALF + 5 && Math.abs(z) < HALF + 5) {
    for (const p of PADS) { const d = rect(p, x, z); if (d < p[4]) y = lerp(p.y, y, smooth(0, p[4], d)); }
    for (const p of FIELDS) { const d = rect(p, x, z); if (d === 0 && p[4] !== 'veg') y -= .22; }
    const [rd, k] = near(ROAD, x, z); if (rd < 5) y = lerp(roadY[k], y, smooth(2.1, 5, rd));
  }
  return y - 1.75 * (1 - smooth(1.8, 6, sd)) - .25 * (1 - smooth(0, 2, sd));
}
export const WATER_Y = -1.12;

const G = new Float32Array(N * N);
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) G[j * N + i] = height(i / (N - 1) * S - HALF, j / (N - 1) * S - HALF);
export function H(x, z) {
  const u = (x + HALF) / S * (N - 1), v = (z + HALF) / S * (N - 1); if (u < 0 || v < 0 || u >= N - 1 || v >= N - 1) return height(x, z);
  const i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * N + i; return lerp(lerp(G[k], G[k + 1], a), lerp(G[k + N], G[k + N + 1], a), b);
}
export const heightTex = (() => { const d = new Uint16Array(N * N); for (let i = 0; i < d.length; i++) d[i] = T.DataUtils.toHalfFloat(G[i]); const t = new T.DataTexture(d, N, N, T.RedFormat, T.HalfFloatType); t.magFilter = t.minFilter = T.LinearFilter; t.needsUpdate = true; return t; })();

// 바닥 마스크 R=흙 G=논 B=풀 없음
export const MASK_N = 1024;
export const mask = (() => {
  const c = document.createElement('canvas'); c.width = c.height = MASK_N; const g = c.getContext('2d', { willReadFrequently: true }), k = MASK_N / S;
  g.fillStyle = '#000'; g.fillRect(0, 0, MASK_N, MASK_N); g.setTransform(k, 0, 0, k, MASK_N / 2, MASK_N / 2); g.globalCompositeOperation = 'lighter'; g.lineCap = g.lineJoin = 'round';
  const line = (pts, w, col) => { g.strokeStyle = col; for (const f of [1.5, 1, .6]) { g.lineWidth = w * f; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p.x ?? p[0], p.z ?? p[1]) : g.moveTo(p.x ?? p[0], p.z ?? p[1])); g.stroke(); } };
  line(ROAD, 3.7, 'rgb(40,0,0)'); line(ROAD, 2.5, 'rgb(0,0,90)');
  for (const d of DIRT) line(new T.CatmullRomCurve3(d.map(p => new T.Vector3(p[0], 0, p[1]))).getPoints(20), 1.9, 'rgb(90,0,10)');
  line(STREAM, 3.6, 'rgb(70,0,85)');
  const r = (a, col, m = 0) => { g.fillStyle = col; g.fillRect(a[0] + m, a[1] + m, a[2] - a[0] - 2 * m, a[3] - a[1] - 2 * m); };
  for (const f of FIELDS) r(f, f[4] === 'rice' ? 'rgb(0,255,255)' : f[4] === 'stubble' ? 'rgb(0,120,255)' : 'rgb(150,0,255)');
  for (const [n, l] of Object.entries(LOTS)) { r(l, 'rgb(190,0,120)', .3); r(l, 'rgb(60,0,100)', 1.2); }
  r([-23, 12.5, -14, 20], 'rgb(150,0,60)');
  return new Uint8Array(g.getImageData(0, 0, MASK_N, MASK_N).data);
})();
export const maskAt = (x, z) => { const i = clamp((x / S + .5) * MASK_N | 0, 0, MASK_N - 1), j = clamp((z / S + .5) * MASK_N | 0, 0, MASK_N - 1), k = (j * MASK_N + i) * 4; return [mask[k] / 255, mask[k + 1] / 255, mask[k + 2] / 255]; };
export const maskTex = (() => { const t = new T.DataTexture(mask, MASK_N, MASK_N, T.RGBAFormat); t.magFilter = T.LinearFilter; t.minFilter = T.LinearFilter; t.needsUpdate = true; return t; })();
