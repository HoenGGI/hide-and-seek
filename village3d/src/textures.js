// 이미지 파일 없이 코드로 굽는 텍스처
import * as T from 'three';
import { fbm, vnoise, rng, clamp, lerp, smooth } from './util.js';

const mix3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
function finish(data, n, srgb = true) {
  const t = new T.DataTexture(data, n, n, T.RGBAFormat); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter;
  t.generateMipmaps = true; t.anisotropy = 8; if (srgb) t.colorSpace = T.SRGBColorSpace; t.needsUpdate = true; return t;
}
// fn(u,v) -> [r,g,b(0..255), 높이] : 색 + 노멀맵
function bake(n, fn, bump = 2) {
  const c = new Uint8Array(n * n * 4), h = new Float32Array(n * n), m = new Uint8Array(n * n * 4);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x, r = fn(x / n, y / n); c[i * 4] = clamp(r[0], 0, 255); c[i * 4 + 1] = clamp(r[1], 0, 255); c[i * 4 + 2] = clamp(r[2], 0, 255); c[i * 4 + 3] = 255; h[i] = r[3]; }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const X = (h[y * n + (x + n - 1) % n] - h[y * n + (x + 1) % n]) * bump * n / 256, Y = (h[((y + n - 1) % n) * n + x] - h[((y + 1) % n) * n + x]) * bump * n / 256, l = 1 / Math.hypot(X, Y, 1), i = (y * n + x) * 4;
    m[i] = (X * l * .5 + .5) * 255; m[i + 1] = (Y * l * .5 + .5) * 255; m[i + 2] = (l * .5 + .5) * 255; m[i + 3] = 255;
  }
  return { map: finish(c, n), normalMap: finish(m, n, false) };
}

export function makeTextures() {
  const R = {};
  // 여러 주파수의 잡음 (선형)
  { const n = 256, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n, v = y / n, i = (y * n + x) * 4; d[i] = clamp((fbm(u * 6, v * 6, 5, 6) - .5) * 1.7 + .5) * 255; d[i + 1] = fbm(u * 16 + 3, v * 16, 3, 16) * 255; d[i + 2] = vnoise(u * 64, v * 64, 64) * 255; d[i + 3] = 255; } R.noise = finish(d, n, false); }

  // 풀밭: 짧은 획을 겹쳐 그린다
  {
    const n = 512, r = rng(3), c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'); g.fillStyle = '#4a5526'; g.fillRect(0, 0, n, n);
    for (let i = 0; i < 9000; i++) { const x = r() * n, y = r() * n, a = r() * 6.3, l = 6 + r() * 14, k = r(); g.strokeStyle = k < .16 ? `rgba(150,136,76,.55)` : `rgba(${60 + r() * 60 | 0},${78 + r() * 56 | 0},${28 + r() * 22 | 0},.6)`; g.lineWidth = .8 + r() * 1.4; for (const ox of [0, x > n - 20 ? -n : n]) { g.beginPath(); g.moveTo(x + ox, y); g.lineTo(x + ox + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } }
    const d = g.getImageData(0, 0, n, n).data; R.grass = finish(new Uint8Array(d), n);
  }
  // 마사토 흙
  R.dirt = bake(512, (u, v) => { const a = fbm(u * 8, v * 8, 5, 8), b = vnoise(u * 90, v * 90, 90), p = smooth(.86, .95, vnoise(u * 44 + 9, v * 44, 44)); const c = mix3([150, 122, 90], [190, 164, 126], a); const k = .86 + b * .2; return [c[0] * k + p * 16, c[1] * k + p * 18, c[2] * k + p * 22, a * .5 + b * .22 + p * .5]; }, 2.6);
  R.concrete = bake(512, (u, v) => { const a = fbm(u * 5, v * 5, 5, 5), b = vnoise(u * 120, v * 120, 120), h = smooth(.93, .97, vnoise(u * 60, v * 60 + 5, 60)), s = smooth(.55, .8, fbm(u * 3 + 7, v * 9, 4, 3)); const k = 176 + (a - .5) * 46 + (b - .5) * 20 - h * 46 - s * 22; return [k, k * .985, k * .94, .5 + b * .18 - h * .5 + a * .3]; }, 1.6);
  R.plaster = bake(512, (u, v) => { const a = fbm(u * 6, v * 6, 5, 6), b = fbm(u * 40, v * 40, 2, 40); const st = smooth(.6, .85, fbm(u * 18, v * 2, 3, 18)); const k = 236 - st * 16 + (a - .5) * 22 + (b - .5) * 10; return [k, k * .99, k * .965, a * .4 + b * .35]; }, 1.5);
  R.wood = bake(512, (u, v) => { const w = fbm(u * 5, v * 1.0 * 5, 3, 5), g1 = vnoise(u * 60 + w * 5, v * 3, 60 * 1), g2 = vnoise(u * 160, v * 6, 160), pl = Math.min(1, Math.abs(((u * 6) % 1) - .5) * -40 + 20.4); const k = (.62 + g1 * .34 + g2 * .16) * (pl < .5 ? .5 : 1); return [222 * k, 206 * k, 184 * k, k]; }, 1.4);
  // 낡은 금속 지붕 (색은 정점색으로 입힘)
  R.metal = bake(512, (u, v) => { const a = fbm(u * 6, v * 3, 5, 3 * 1 && 6), s = smooth(.52, .8, fbm(u * 26, v * 2, 3, 26)), ru = smooth(.7, .82, fbm(u * 9 + 4, v * 9, 5, 9)); const k = 224 + (a - .5) * 60 - s * 40; return mix3([k, k, k], [150, 96, 62], ru * .75).concat(a * .2 - ru * .2); }, 1);
  // 기와
  R.tile = bake(256, (u, v) => { const a = fbm(u * 8, v * 8, 4, 8), b = vnoise(u * 70, v * 70, 70), st = Math.abs(((v * 6) % 1)) < .07 ? .55 : 1; const l = smooth(.62, .8, fbm(u * 5 + 3, v * 5, 4, 5)); const k = (74 + a * 44 + b * 14) * st; return [k * .96 + l * 12, k + l * 14, k * 1.05, a * .4 + (st < 1 ? 0 : .5)]; }, 1.4);
  R.stone = bake(256, (u, v) => { const a = fbm(u * 6, v * 6, 5, 6), b = vnoise(u * 60, v * 60, 60), l = smooth(.6, .75, fbm(u * 4 + 8, v * 4, 4, 4)); const k = 148 + (a - .5) * 90 + (b - .5) * 34; return mix3([k * 1.02, k * .98, k * .9], [110, 116, 74], l * .55).concat(a + b * .25); }, 3);
  // 붉은 벽돌 타일 띠
  R.brick = bake(512, (u, v) => { const row = Math.floor(v * 26), x = u * 9 + (row % 2) * .5, fx = x % 1, fy = (v * 26) % 1, m = fx < .05 || fy < .14; const t = vnoise(Math.floor(x) * 3.3, row * 2.7, 256), a = fbm(u * 20, v * 20, 3, 20); if (m) return [170, 160, 146, 0]; const k = .78 + t * .3 + (a - .5) * .3; return [164 * k, 106 * k, 82 * k, .8 + a * .3]; }, 1.6);
  R.bark = bake(256, (u, v) => { const w = fbm(u * 4, v * 4, 3, 4), a = Math.abs(vnoise(u * 14 + w * 3, v * 5, 14) - .5) * 2, b = fbm(u * 20, v * 20, 3, 20); const k = .45 + a * .55 + (b - .5) * .4; return [150 * k, 130 * k, 108 * k, a + b * .3]; }, 3.4);
  // 벼 이삭이 빽빽한 윗면
  {
    const n = 512, r = rng(12), c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'); g.fillStyle = '#5d5320'; g.fillRect(0, 0, n, n);
    for (let i = 0; i < 12000; i++) { const x = r() * n, y = r() * n, a = r() * 6.3, l = 5 + r() * 12, k = i / 12000 * .5 + r() * .5; g.strokeStyle = r() < .3 ? `rgb(${90 + k * 60 | 0},${104 + k * 46 | 0},${34 + k * 18 | 0})` : `rgb(${120 + k * 98 | 0},${98 + k * 72 | 0},${36 + k * 34 | 0})`; g.lineWidth = 1 + r() * 2; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l, y + Math.sin(a) * l, x + Math.cos(a) * l * 1.3, y + Math.sin(a) * l + 4); g.stroke(); }
    R.rice = finish(new Uint8Array(g.getImageData(0, 0, n, n).data), n);
  }

  // ---- 잎 카드 (알파) ----
  const card = (n, draw, avg) => {
    const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d', { willReadFrequently: true }); draw(g, n);
    const d = new Uint8Array(g.getImageData(0, 0, n, n).data); for (let i = 0; i < d.length; i += 4) if (d[i + 3] < 8) { d[i] = avg[0]; d[i + 1] = avg[1]; d[i + 2] = avg[2]; d[i + 3] = 0; }
    const t = finish(d, n); t.wrapS = t.wrapT = T.ClampToEdgeWrapping; return t;
  };
  const leaf = (g, x, y, a, l, w, col) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = col; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * .45, -w, l, 0); g.quadraticCurveTo(l * .45, w, 0, 0); g.fill(); g.strokeStyle = 'rgba(40,50,20,.25)'; g.lineWidth = 1; g.beginPath(); g.moveTo(0, 0); g.lineTo(l, 0); g.stroke(); g.restore(); };
  R.leaf = card(256, (g, n) => {
    const r = rng(21), cx = n / 2, cy = n / 2;
    for (let t = 0; t < 11; t++) { const a = t / 11 * 6.28 + r() * .5, L = n * (.3 + r() * .15); g.strokeStyle = '#5b4c36'; g.lineWidth = 2; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a) * L, cy + Math.sin(a) * L); g.stroke(); for (let i = 0; i < 13; i++) { const q = .2 + i / 13 * .85, k = 150 + r() * 95; leaf(g, cx + Math.cos(a) * L * q, cy + Math.sin(a) * L * q, a + (i % 2 ? 1 : -1) * (.6 + r() * .5), n * (.075 + r() * .035), n * .024, `rgb(${k * .93 | 0},${k | 0},${k * .62 | 0})`); } }
  }, [180, 194, 120]);
  R.needle = card(256, (g, n) => {
    const r = rng(33); for (let t = 0; t < 26; t++) { const a0 = r() * 6.28, d = Math.sqrt(r()) * n * .32, x = n / 2 + Math.cos(a0) * d, y = n / 2 + Math.sin(a0) * d; for (let i = 0; i < 34; i++) { const a = r() * 6.28, l = n * (.08 + r() * .055), k = 130 + r() * 110; g.strokeStyle = `rgb(${k * .82 | 0},${k | 0},${k * .7 | 0})`; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l * .8); g.stroke(); } }
  }, [140, 170, 118]);
  R.petal = card(128, (g, n) => { // 코스모스 꽃
    g.translate(n / 2, n / 2); for (let i = 0; i < 8; i++) { g.save(); g.rotate(i / 8 * 6.283); const q = g.createLinearGradient(0, 0, n * .48, 0); q.addColorStop(0, '#d9d0d6'); q.addColorStop(1, '#fff'); g.fillStyle = q; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(n * .2, -n * .2, n * .4, -n * .19, n * .48, -n * .08); g.lineTo(n * .45, -n * .02); g.lineTo(n * .49, n * .03); g.lineTo(n * .45, n * .09); g.bezierCurveTo(n * .36, n * .18, n * .2, n * .14, 0, 0); g.fill(); g.restore(); }
    g.fillStyle = '#e8b020'; g.beginPath(); g.arc(0, 0, n * .09, 0, 7); g.fill();
  }, [240, 225, 235]);
  R.plume = card(128, (g, n) => { const r = rng(8); for (let i = 0; i < 260; i++) { const t = r(), x = n / 2 + (r() - .5) * 8, y = n * (.97 - t * .75), a = -1.57 + (r() - .5) * 1.5, l = n * (.1 + .13 * Math.sin(t * 3)); const k = 200 + r() * 55 | 0; g.strokeStyle = `rgba(${k},${k * .95 | 0},${k * .86 | 0},.8)`; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } }, [232, 222, 200]);
  R.puff = card(64, (g, n) => { const q = g.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); q.addColorStop(0, 'rgba(255,255,255,.7)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, n, n); }, [255, 255, 255]);
  return R;
}

// 글씨·벽화 등 캔버스 그림
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; }
