// 집, 담장, 장독대, 전봇대, 정류장 등 사람이 만든 것들
import * as T from 'three';
import { U, FNOISE, patch, rng, lerp, clamp, smooth, tube, box, ball, cyl, lathe, surf, weld, Kit, M, V3, fbm } from './util.js';
import { canvasTex } from './textures.js';
import { H, ROAD, ROAD_W, LOTS, FIELDS, WATER_Y, baseY } from './world.js';

const FONT = '"Gowun Batang","Nanum Myeongjo","Batang",serif', SANS = '"Gowun Dodum","Noto Sans KR","Malgun Gothic","Apple SD Gothic Neo",sans-serif';

export function makeMaterials(tx) {
  const std = (o, p) => patch(new T.MeshStandardMaterial({ vertexColors: true, roughness: .9, ...o }), p);
  const nz = { uNoise: { value: tx.noise } };
  const grime = k => ({ uniforms: nz, fPars: FNOISE, fColor: `{vec4 a=texture2D(uNoise,vWp.xz*.11+vWp.y*.13);diffuseColor.rgb*=1.-${k}*smoothstep(.4,.8,a.r)*(.5+a.g);}` });
  const lamp = `totalEmissiveRadiance+=vec3(1.,.62,.27)*uNight*`;
  return {
    plaster: std({ ...tx.plaster, normalScale: new T.Vector2(.6, .6) }, grime('.22')),
    wood: std({ ...tx.wood, roughness: .82, side: T.DoubleSide }, grime('.3')),
    metal: std({ ...tx.metal, roughness: .55, side: T.DoubleSide }, { ...grime('.25'), reflect: '.35', f0: '.06' }),
    tile: std({ ...tx.tile, roughness: .78, side: T.DoubleSide }, grime('.3')),
    concrete: std({ ...tx.concrete }, grime('.35')),
    stone: std({ ...tx.stone, normalScale: new T.Vector2(.6, .6) }, grime('.3')), granite: std({ ...tx.concrete, normalScale: new T.Vector2(.5, .5) }, grime('.35')), brick: std({ ...tx.brick }, grime('.25')),
    paint: std({ roughness: .7, side: T.DoubleSide }, grime('.15')),
    gloss: std({ roughness: .32 }, { reflect: '.8', f0: '.05' }),
    steel: std({ roughness: .4, metalness: .3 }, { reflect: '.7', f0: '.2' }),
    glass: std({ roughness: .1, color: '#2c3a40' }, { reflect: '.95', f0: '.12', fEmis: lamp + '.85*smoothstep(-.2,.9,vColor.r)*(.8+.22*sin(vWp.x*1.9+vWp.z*1.3)*sin(vWp.y*2.1));' }),
    paper: std({ ...tx.plaster, roughness: 1 }, { fEmis: lamp + '.62;' }),
    bulb: std({ roughness: .5 }, { fEmis: `totalEmissiveRadiance+=vec3(1.,.72,.40)*uNight*9.;` }),
    vinyl: std({ roughness: .35, transparent: true, opacity: .55, side: T.DoubleSide, depthWrite: false }, { reflect: '.6', f0: '.1' }),
    bark: std({ ...tx.bark }), pinebark: std({ ...tx.bark, color: '#e09a72' }),
    rock: patch(new T.MeshStandardMaterial({ ...tx.stone, roughness: .95 }), { fColor: `{float w=smoothstep(${WATER_Y + .22},${WATER_Y + .02},vWp.y);diffuseColor.rgb*=1.-w*.55;}` }),
  };
}

// ---- 공용 부품 ----
function win(k, x, y, z, w, h, { frame = '#e9ebe8', key = 'paint', bars = false, div = 2, lit = 1, ry = 0 } = {}) {
  k.in(M(x, y, z, 0, ry), k => {
    const f = .055, g = lit ? '#ffffff' : '#000000';
    k.box('glass', w - f, h - f, .02, 0, 0, .012, g);
    k.box(key, w + f, f, .09, 0, h / 2, .03, frame); k.box(key, w + f * 2, f * 1.2, .13, 0, -h / 2, .045, frame);
    for (const s of [-1, 1]) k.box(key, f, h, .09, s * w / 2, 0, .03, frame);
    for (let i = 1; i < div; i++) k.box(key, f * .9, h, .06, -w / 2 + w * i / div, 0, .03, frame);
    if (bars) { for (let i = 0; i <= Math.round(w / .13); i++) k.box('steel', .014, h, .014, -w / 2 + w * i / Math.round(w / .13), 0, .13, '#b8bcbc'); for (const s of [-.42, 0, .42]) k.box('steel', w, .02, .012, 0, h * s, .13, '#b8bcbc'); }
  });
}
function paperDoor(k, x, y, z, w, h, ry = 0, col = '#5f4a36') { // 띠살문
  k.in(M(x, y, z, 0, ry), k => {
    k.box('paper', w, h, .02, 0, 0, 0, '#f3ead6'); for (const s of [-1, 1]) { k.box('wood', .06, h, .06, s * w / 2, 0, .015, col); k.box('wood', w, .06, .06, 0, s * h / 2, .015, col); }
    k.box('wood', w, h * .2, .035, 0, -h * .4, .012, col); const n = Math.round(w / .085); for (let i = 1; i < n; i++) k.box('wood', .014, h * .78, .02, -w / 2 + w * i / n, h * .1, .018, col);
    for (const q of [-.22, .08, .11, .14, .4]) for (const e of q === .08 || q === .11 ? [0, .03] : [0, .035]) k.box('wood', w, .013, .02, 0, h * q + e, .02, col);
    k.add('steel', new T.TorusGeometry(.03, .006, 6, 12), M(w * .4, -.05, .05), '#3a3632');
  });
}

// ---- 기와지붕(팔작) ----
function giwa(k, { We, D, Rh, Wr, v0 = .42, lift = .45, gap = .27, rib = .075, gable = '#cfc3ab', raft = true, wallD }) {
  const w = v => v < v0 ? Wr : lerp(Wr, We, (v - v0) / (1 - v0)), y = v => Rh * Math.pow(Math.max(0, 1 - v), 1.28), up = (u, v) => lift * Math.pow(Math.abs(u), 3.2) * v * v;
  const F = (s, u, v, o = 0) => V3(u * w(v), y(v) + up(u, v) + o, s * D * v), G = (s, t, v, o = 0) => V3(s * w(v), y(v) + up(1, v) * Math.pow(Math.abs(t), 3.2) + o, t * D * v);
  const roof = '#8b9096';
  for (const s of [-1, 1]) {
    for (const [key, o, c] of [['tile', 0, '#7c8288'], ['wood', -.13, '#75604a']]) { k.add(key, surf((a, b) => F(s, a * 2 - 1, b, o), 28, 14, We, D), null, c); k.add(key, surf((a, b) => G(s, a * 2 - 1, lerp(v0, 1, b), o), 20, 8, D, We - Wr), null, c); }
    k.add('tile', surf((a, b) => F(s, a * 2 - 1, 1, -b * .13), 28, 1, We, .1), null, '#5e6468'); k.add('tile', surf((a, b) => G(s, a * 2 - 1, 1, -b * .13), 20, 1, D, .1), null, '#5e6468');
    // 수키와 줄
    const line = (at, n) => { const pts = []; for (let i = 0; i <= n; i++) pts.push(at(i / n)); k.add('tile', tube(pts, rib, 6), null, roof); k.add('tile', ball(rib * 1.12, 8, 6), M(pts[n].x, pts[n].y, pts[n].z, 0, 0, 0, 1, 1, .7), '#7a8086'); };
    const nx = Math.floor(We / gap); for (let i = -nx; i <= nx; i++) { const x = i * gap, a = Math.abs(x) <= Wr ? 0 : v0 + (Math.abs(x) - Wr) / (We - Wr) * (1 - v0); if (a < .97) line(t => { const v = lerp(a, 1.01, t); return F(s, x / w(v), v, .015); }, 9); }
    const nz = Math.floor(D / gap); for (let i = -nz; i <= nz; i++) { const z = i * gap, a = Math.max(v0, Math.abs(z) / D); if (a < .97) line(t => { const v = lerp(a, 1.01, t); return G(s, z / (D * v), v, .015); }, 6); }
    // 합각
    { const p = [], uv = []; const n = 8, x = s * (Wr - .22); for (let i = 0; i < n; i++) { const a = i / n * v0, b = (i + 1) / n * v0; for (const q of [-1, 1]) { const A = [x, y(a), q * D * a], B = [x, y(b), q * D * b], C0 = [x, y(v0) - .05, q * D * a], C1 = [x, y(v0) - .05, q * D * b]; for (const t of [A, B, C1, A, C1, C0]) { p.push(...t); uv.push(t[2] / 2, t[1] / 2); } } } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new T.Float32BufferAttribute(p.map((_, i) => i % 3 === 0 ? s : 0), 3)); k.add('wood', g, null, gable); }
    if (raft) { // 서까래
      const wd = wallD ?? D * .62; for (let x = -We + .35; x <= We - .3; x += .34) { const v1 = .985, a = wd / D * .9; const A = F(s, clamp(x / w(a), -1, 1), a, -.2), B = F(s, x / w(v1), v1, -.2); k.add('wood', tube([A, B], .055, 7), null, '#8f6f50'); k.add('paint', new T.CircleGeometry(.054, 8), M(B.x, B.y, B.z + s * .003, 0, s > 0 ? 0 : Math.PI), '#c9b08a'); }
      for (let z = -D + .4; z <= D - .35; z += .34) { const B = G(s, z / (D * .985), .985, -.2), A = G(s, clamp(z / (D * .72), -1, 1), .72, -.2); k.add('wood', tube([A, B], .055, 7), null, '#8f6f50'); }
    }
  }
  // 마루들 (용마루·내림마루·추녀마루)
  const beam = (pts, hh, ww) => { for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], d = V3().subVectors(b, a), l = d.length(), ry = Math.atan2(-d.z, d.x), rz = Math.asin(d.y / l), c = a.clone().lerp(b, .5); for (const [h0, h1, w0, col, key] of [[0, .42, 1, '#d9d4c6', 'plaster'], [.42, .58, 1.15, '#5e646a', 'tile'], [.58, .72, .95, '#cfcabd', 'plaster'], [.72, 1, 1.2, '#666c72', 'tile']]) k.add(key, box(l + .03, hh * (h1 - h0), ww * w0), M(c.x, c.y + hh * (h0 + h1) / 2, c.z, 0, ry, rz), col); } };
  { const p = []; for (let i = 0; i <= 12; i++) { const t = i / 6 - 1; p.push(V3(t * (Wr + .1), Rh + .02 + .2 * t * t, 0)); } beam(p, .42, .24); for (const s of [-1, 1]) k.add('tile', box(.1, .55, .3), M(s * (Wr + .15), Rh + .5, 0, 0, 0, -s * .15), '#5e646a'); }
  for (const s of [-1, 1]) for (const q of [-1, 1]) { const a = [], b = []; for (let i = 0; i <= 5; i++) a.push(F(q, s * (1 - .1 / Wr), v0 * i / 5 * 1.04, 0)); for (let i = 0; i <= 7; i++) b.push(F(q, s, lerp(v0, .99, i / 7), 0)); beam(a, .24, .2); beam(b, .24, .2); }
}

export function buildVillage(scene, tx, mats) {
  const k = new Kit(), R = rng(31), stones = [];
  const at = (x, z, ry, fn) => k.in(M(x, H(x, z), z, 0, ry), fn);

  // 돌담: 돌을 하나씩 쌓는다
  const stoneWall = (x0, z0, x1, z1, h, cap) => {
    const L = Math.hypot(x1 - x0, z1 - z0), ry = Math.atan2(-(z1 - z0), x1 - x0), n = Math.max(1, Math.round(L / 2));
    for (let s = 0; s < n; s++) {
      const a = (s + .5) / n, x = lerp(x0, x1, a), z = lerp(z0, z1, a), l = L / n;
      k.in(M(x, H(x, z), z, 0, ry), k => {
        k.box('stone', l + .02, h - .06, .3, 0, h / 2 - .1, 0, '#8a7458'); k.solid(0, 0, l + .1, .5);
        for (let y = .06; y < h - .08;) { const rh = .14 + R() * .09; for (let u = -l / 2; u < l / 2;) { const w = .17 + R() * .22; for (const q of [-1, 1]) { const p = k.world(u + w / 2, y + rh / 2, q * .15); stones.push([M(p.x, p.y, p.z, R() * .3, ry + R() * .2 + (q > 0 ? 0 : 3.14), (R() - .5) * .3, w * .60, rh * .68, .12 + R() * .06), .72 + R() * .5, R()]); } u += w; } y += rh; }
        if (cap) {
          for (const q of [-1, 1]) { k.add('tile', box(l + .02, .05, .42), M(0, h + .06, q * .17, q * .42), '#767c82'); for (let u = -l / 2 + .12; u < l / 2; u += .25) { k.add('tile', cyl(.05, .055, .42, 7), M(u, h + .11, q * .18, q * .42 + 1.57), '#8a9096'); } }
          k.add('tile', cyl(.085, .085, l + .02, 8), M(0, h + .2, 0, 0, 0, 1.57), '#666c72');
        } else for (let u = -l / 2; u < l / 2; u += .3) { const p = k.world(u + .15, h - .05, 0); stones.push([M(p.x, p.y, p.z, 0, ry + R() * .4, 0, .2, .08 + R() * .05, .2), .8 + R() * .4, R()]); }
      });
    }
  };
  // 블록 담 (흰 칠)
  const blockWall = (x0, z0, x1, z1, h, col) => { const L = Math.hypot(x1 - x0, z1 - z0), ry = Math.atan2(-(z1 - z0), x1 - x0), n = Math.max(1, Math.round(L / 3)); for (let s = 0; s < n; s++) { const a = (s + .5) / n, x = lerp(x0, x1, a), z = lerp(z0, z1, a), l = L / n; at(x, z, ry, k => { k.box('plaster', l + .01, h + .4, .16, 0, h / 2 - .2, 0, col); k.box('concrete', l + .01, .07, .24, 0, h + .03, 0, '#d8d4c8'); k.box('concrete', l + .01, .5, .2, 0, 0, 0, '#a9a498'); k.solid(0, 0, l + .1, .3); }); } };

  // ---- 항아리 ----
  const POT = lathe([[0, 0], [.17, 0], [.2, .02], [.29, .2], [.33, .38], [.31, .56], [.23, .68], [.2, .7], [.2, .73], [.235, .76], [.22, .775], [0, .775]], 22), LID = lathe([[0, .1], [.05, .1], [.06, .075], [.2, .045], [.26, 0], [.25, -.015], [0, 0]], 22);
  const onggi = (k, x, y, z, s, c) => { k.add('gloss', POT, M(x, y, z, 0, R() * 6, 0, s, s * (.85 + R() * .3), s), c); k.add('gloss', LID, M(x, y + .775 * s * 1.0, z, 0, 0, 0, s), c); };
  const jars = (k, x, z, nx, nz) => { k.box('stone', nx * .72 + .3, .3, nz * .72 + .3, x, .12, z, '#c9c0b0'); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const s = lerp(1.25, .62, j / Math.max(1, nz - 1)) * (.85 + R() * .25); k.add('gloss', POT, M(x + (i - (nx - 1) / 2) * .72, .27, z + (j - (nz - 1) / 2) * .7, 0, 0, 0, s), ['#5a3018', '#6b3a1e', '#47281a'][R() * 3 | 0]); k.add('gloss', LID, M(x + (i - (nx - 1) / 2) * .72, .27 + .765 * s, z + (j - (nz - 1) / 2) * .7, 0, 0, 0, s), ['#5a3018', '#6b3a1e', '#7a4726'][R() * 3 | 0]); } k.solid(x, z, nx * .72 + .3, nz * .72 + .3); };
  const tub = (k, x, y, z, s) => { k.add('gloss', lathe([[0, .02], [.24, 0], [.36, .3], [.385, .3], [.385, .33], [.34, .33], [.23, .04], [0, .04]], 20), M(x, y, z, 0, 0, 0, s), '#8a2f22'); };

  // ---- 골강판 지붕 농가 ----
  const farmhouse = ({ w, d, h, roof, roof2, band, wall, frame }) => {
    const e = .75, pl = .42, rise = 1.75, ov = .55, sl = d / 2 + e;
    k.box('concrete', w + .9, pl + .5, d + 1.7, 0, pl / 2 - .25, .35, '#c9c5ba'); k.floor(0, pl, .35, w + .9, d + 1.7); k.box('concrete', 1.9, .22, .55, -.2, .1, d / 2 + 1.45, '#bdb8ac'); k.floor(-.2, .21, d / 2 + 1.45, 1.9, .55);
    k.solid(0, 0, w, d);
    // 벽
    k.box('plaster', w, h, d, 0, pl + h / 2, 0, wall); k.box('brick', w + .05, .85, d + .05, 0, pl + .425, 0, band); k.box('concrete', w + .09, .06, d + .09, 0, pl + .87, 0, '#d9d6cc');
    { const g = new T.BufferGeometry(), y0 = pl + h, y1 = pl + h + rise * (d / 2) / sl; const p = [], uv = [], n = []; for (const s of [-1, 1]) { const a = [[s * w / 2, y0, -d / 2], [s * w / 2, y0, d / 2], [s * w / 2, y1, 0]]; if (s > 0) a.reverse(); a.forEach(q => { p.push(...q); uv.push(q[2] / 2, q[1] / 2); n.push(s, 0, 0); }); } g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); k.add('plaster', g, null, wall); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) k.box('paint', .04, .03, .42, s * (w / 2 + .01), y0 + .38 + i * .09, 0, '#6e6a60', 0, 0, 0); }
    // 앞면: 유리 미닫이 + 창
    const mw = w * .46, zf = d / 2; k.box('glass', mw, 2.0, .05, -.2, pl + 1.06, zf + .03, '#fff'); for (let i = 0; i <= 6; i++) k.box('steel', i % 3 ? .05 : .09, 2.05, .1, -.2 - mw / 2 + mw * i / 6, pl + 1.06, zf + .06, frame); for (const y of [.06, .78, 2.1]) k.box('steel', mw + .1, .075, .11, -.2, pl + y, zf + .06, frame);
    k.box('glass', mw, .02, .02, -.2, pl + .4, zf + .02, '#000');
    win(k, w * .36, pl + 1.55, zf + .01, 1.15, 1.0, { frame, bars: true }); win(k, -w * .40, pl + 1.6, zf + .01, .95, .9, { frame, bars: true, lit: 0 });
    for (const s of [-1, 1]) win(k, s * w / 2, pl + 1.6, -.4, .95, .8, { frame, ry: s * Math.PI / 2, lit: s > 0 ? 1 : 0 }); win(k, -1.8, pl + 1.7, -d / 2, 1.1, .7, { frame, ry: Math.PI, bars: true }); win(k, 2.2, pl + 1.7, -d / 2, 1.1, .7, { frame, ry: Math.PI });
    // 지붕: 실제 골을 만든다
    const nr = Math.round((w + ov * 2) / .19), y0 = pl + h + .04;
    for (const s of [-1, 1]) {
      const f = (a, b, o = 0) => { const x = (a - .5) * (w + ov * 2), t = b, z = s * sl * t, r = Math.cos(a * nr * 6.2832) * .022; return V3(x, y0 + rise * (1 - t) + r + o - .02 * Math.sin(t * Math.PI), z); };
      k.add('metal', surf((a, b) => f(a, b), nr * 6, 5, w / 2, sl / 1.4), null, roof); k.add('wood', surf((a, b) => f(a, b, -.09), 2, 2, w / 2, 2), null, '#9a8468');
      k.add('paint', surf((a, b) => { const p = f(a, 1, 0); p.y = y0 - .02 - b * .16; p.z = s * (sl - .02); return p; }, 1, 1), null, '#e4e0d4');
      for (const q of [-1, 1]) { const A = V3(q * (w / 2 + ov), y0 + rise + .02, 0), B = V3(q * (w / 2 + ov), y0 + .0, s * sl), l = A.distanceTo(B), c = A.clone().lerp(B, .5); k.add('metal', box(.09, .17, l), M(c.x, c.y - .02, c.z, Math.atan2(A.y - B.y, B.z - A.z) * 1 + (s < 0 ? 0 : 0), 0, 0), roof2); }
      k.add('metal', surf((a, b) => { const q = Math.PI * (1 + b); return V3((a - .5) * (w + ov * 2), y0 - .07 + Math.sin(q) * .065, s * (sl + .07) + Math.cos(q) * .07); }, 1, 6), null, '#d5d8d6'); k.add('metal', cyl(.035, .035, h + .2, 8), M(w / 2 + .3, pl + h / 2 - .1, s * (sl - .1)), '#d5d8d6');
    }
    k.add('metal', surf((a, b) => { const q = Math.PI * b; return V3((a - .5) * (w + ov * 2 + .1), y0 + rise + .0 + Math.sin(q) * .11, Math.cos(q) * .19); }, 1, 8), null, roof2);
    // 굴뚝, 가스통, 실외기, 접시안테나
    k.add('steel', cyl(.07, .07, 2.7, 10), M(-w / 2 - .22, pl + 1.6, -1.6), '#a8aba8'); k.add('steel', cyl(.12, .12, .16, 10), M(-w / 2 - .22, pl + 3, -1.6), '#8e918e');
    for (const o of [0, .42]) { k.add('gloss', lathe([[0, 0], [.17, 0], [.18, .06], [.18, .85], [.12, .98], [.05, 1.0], [.05, 1.08], [0, 1.08]], 16), M(w / 2 + .3, pl, .9 + o), '#8d9291'); k.add('steel', new T.TorusGeometry(.1, .015, 6, 14), M(w / 2 + .3, pl + 1.1, .9 + o, 1.57), '#777c7b'); }
    k.box('paint', .32, .62, .82, w / 2 + .3, pl + .36, -1.7, '#e6e4dc'); k.add('paint', new T.CircleGeometry(.24, 18), M(w / 2 + .465, pl + .36, -1.62, 0, 1.57), '#3b3f40');
    k.in(M(w / 2 - .6, y0 + rise * .55, -sl * .4, 0, 2.6), k => { k.add('steel', cyl(.02, .02, .9, 6), M(0, .3, 0), '#999'); k.add('paint', new T.SphereGeometry(.42, 18, 6, 0, 6.29, 0, .75), M(0, .85, -.25, 1.1), '#e8e8e4'); });
  };

  // ===== 파란 지붕 집 =====
  { const L = LOTS.blue, y = H(18, 4); k.in(M(18.5, y, 2.6), k => {
      farmhouse({ w: 10.6, d: 5.6, h: 2.45, roof: '#2d6da8', roof2: '#245a8c', band: '#ffffff', wall: '#f6edd6', frame: '#dfe3e2' });
      // 마당 살림
      jars(k, -8.3, -.2, 3, 4);
      k.in(M(4.5, 0, 8), k => { // 돗자리에 말리는 고추
        k.box('paint', 3.3, .02, 2.2, 0, .05, 0, '#2f63a0'); k.box('paint', 3.32, .021, .08, 0, .051, .85, '#d8dde2'); k.box('paint', 3.32, .021, .08, 0, .051, -.85, '#d8dde2');
        const pep = lathe([[0, 0], [.012, .006], [.0155, .03], [.013, .07], [.006, .105], [0, .115]], 6); for (let i = 0; i < 900; i++) { const x = (R() - .5) * 2.9, z = (R() - .5) * 1.8; k.add('gloss', pep, M(x, .075 + R() * .05, z, 1.57 + (R() - .5) * .5, R() * 6.28, 0, 1 + R() * .4), ['#a3160f', '#b81f12', '#8a100d', '#c43018'][R() * 4 | 0]); } });
      // 빨랫줄
      k.in(M(-3.8, 0, 9.2), k => { for (const x of [-2.6, 2.6]) { k.add('steel', cyl(.03, .03, 2.1, 8), M(x, 1.05, 0), '#8d9396'); k.box('steel', .04, .04, .6, x, 2.05, 0, '#8d9396'); k.round(x, 0, .12); } for (const z of [-.25, .25]) k.add('paint', tube([V3(-2.6, 2.06, z), V3(-1.2, 1.98, z), V3(0, 1.95, z), V3(1.2, 1.98, z), V3(2.6, 2.06, z)], .006, 4), null, '#d8d8d0');
        const cl = (x, z, w, h, c, c2) => { k.add('paint', surf((a, b) => V3(x + (a - .5) * w * (1 + b * .06), 1.97 - b * h, z + Math.sin(a * 7 + x * 3) * .035 * b + Math.sin(b * 3) * .04), 10, 8), null, c); if (c2) k.add('paint', surf((a, b) => V3(x + (a - .5) * w * 1.06, 1.97 - h * (.72 + b * .1), z + Math.sin(a * 7 + x * 3) * .03 + .035), 10, 1), null, c2); };
        cl(-1.8, .25, .95, 1.15, '#e9e4da', '#b5495b'); cl(-.75, .25, .55, .65, '#c9556a'); cl(.05, .25, .6, .7, '#dfe6ea'); cl(1.0, .25, .8, .95, '#6f8fae'); cl(-.9, -.25, .5, .9, '#4b5568'); cl(.4, -.25, 1.1, .55, '#ecd9a6'); });
      // 수돗가
      k.in(M(-6.7, 0, 5.4), k => { k.box('concrete', 1.8, .16, 1.5, 0, .06, 0, '#b8b4a8'); k.box('concrete', .16, .95, .16, -.6, .5, -.5, '#c9c5b9'); k.add('steel', tube([V3(-.52, .82, -.5), V3(-.4, .82, -.42), V3(-.34, .72, -.38)], .018, 6), null, '#b9bdbd'); tub(k, .05, .14, -.1, 1); tub(k, .5, .14, .42, .62); k.add('paint', new T.TorusGeometry(.2, .018, 6, 22), M(-.6, .55, -.38, .1), '#3f8a4c'); });
      // 평상
      k.in(M(7.2, 0, 7.4), k => { k.box('wood', 2.2, .06, 1.6, 0, .42, 0, '#d8b183'); for (let i = 0; i < 9; i++) k.box('wood', .22, .02, 1.6, -.98 + i * .245, .46, 0, '#d2a873'); for (const x of [-.95, .95]) for (const z of [-.65, .65]) k.box('wood', .09, .42, .09, x, .2, z, '#a37a4f'); k.floor(0, .47, 0, 2.2, 1.6); k.add('gloss', lathe([[0, .01], [.18, 0], [.3, .1], [.31, .1], [.18, .02], [0, .02]], 20), M(.3, .47, .1), '#c9cdcb'); for (let i = 0; i < 9; i++) k.add('gloss', ball(.055, 10, 8), M(.3 + (R() - .5) * .3, .54 + R() * .05, .1 + (R() - .5) * .3), '#e0701a'); });
      // 개집
      k.in(M(-5, 0, -4.2 + 8.6, 0, .5), k => { });
    });
    stoneWall(L[0], L[1], L[2], L[1], 1.15); stoneWall(L[2], L[1], L[2], L[3], 1.15); stoneWall(L[2], L[3], L[0], L[3], 1.05); stoneWall(L[0], L[3], L[0], 12.2, 1.05); stoneWall(L[0], 8.8, L[0], L[1], 1.05);
    for (const z of [8.7, 12.3]) at(L[0], z, 0, k => { k.box('brick', .42, 1.75, .42, 0, .8, 0, '#fff'); k.box('concrete', .54, .1, .54, 0, 1.72, 0, '#cfcabd'); k.solid(0, 0, .5, .5); });
  }

  // ===== 주황 지붕 집 =====
  { const L = LOTS.orange; k.in(M(-19.5, H(-19, -5), -8.4), k => {
      farmhouse({ w: 9.4, d: 5.2, h: 2.4, roof: '#b9542c', roof2: '#98431f', band: '#cfe0d2', wall: '#e8efe4', frame: '#8a6a4a' });
      jars(k, 8.3, -2.4, 3, 3);
      // 장작더미와 농기구
      k.in(M(-7.6, 0, -1.4), k => { for (let y = 0; y < 8; y++) for (let i = 0; i < 13; i++) { const r = .06 + R() * .03; k.add('bark', cyl(r, r, .55, 7), M((R() - .5) * .06, .1 + y * .135, -1 + i * .16 + (y % 2) * .08, 0, 0, 1.57), '#c9b69a'); k.add('wood', new T.CircleGeometry(r * .95, 7), M(.29 + R() * .02, .1 + y * .135, -1 + i * .16 + (y % 2) * .08, 0, 1.57), '#ecd0a4'); } k.box('metal', .95, .03, 2.5, 0, 1.25, 0, '#8f9a9c', 0, 0, .12); k.solid(0, 0, .8, 2.4); });
      for (let i = 0; i < 4; i++) k.in(M(-4.9 - .0, .42, 1.2 + i * .28, 0, 0, -.12), k => { k.add('wood', cyl(.018, .018, 1.6, 6), M(0, .8, 0), '#b98f5e'); i % 2 ? k.box('steel', .03, .3, .2, 0, 1.6, 0, '#75706a') : k.box('steel', .26, .05, .12, .1, 1.58, 0, '#6d5a4c'); });
      // 텃밭 상자·고무대야·늙은 호박
      tub(k, 3.6, .42, 3.4, 1); for (let i = 0; i < 5; i++) k.add('gloss', new T.TorusGeometry(.12, .11, 10, 18), M(1.7 + i * .42, .5 + (i % 2) * .02, 3.55, 1.57, 0, 0, 1 + R() * .35), ['#c9772a', '#b8661f', '#d08a3a'][i % 3]);
      // 경운기
      k.in(M(7.4, 0, 6.4, 0, -.5), k => tiller(k));
    });
    const c = '#efe6cf'; blockWall(L[0], L[1], L[2], L[1], 1.5, c); blockWall(L[0], L[3], L[0], L[1], 1.5, c); blockWall(L[2], L[3], L[0], L[3], 1.45, c); blockWall(L[2], L[1], L[2], -1.8, 1.45, c); blockWall(L[2], 1.8, L[2], L[3], 1.45, c);
    for (const z of [-1.9, 1.9]) at(L[2], z, 0, k => { k.box('plaster', .4, 1.95, .4, 0, .85, 0, '#efe6cf'); k.box('concrete', .54, .1, .54, 0, 1.86, 0, '#cfcabd'); k.solid(0, 0, .5, .5); });
  }

  function tiller(k) {
    const wheel = (k, x, y, z, r, w) => { k.add('paint', new T.TorusGeometry(r - w / 2, w / 2, 8, 24), M(x, y, z, 0, 1.57, 0, 1, 1, 1.4), '#2a2a28'); k.add('paint', cyl(r * .55, r * .55, w * .7, 14), M(x, y, z, 0, 0, 1.57), '#d8c84a'); for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283; k.add('paint', box(w * 1.3, .05, .04), M(x, y + Math.sin(a) * r, z + Math.cos(a) * r, -a, 0, 0), '#222'); } };
    k.box('gloss', .55, .5, .95, 0, .78, 1.1, '#c5352a'); k.box('paint', .5, .3, .05, 0, .78, 1.59, '#2b2b2b'); k.add('gloss', cyl(.16, .16, .5, 14), M(0, 1.12, 1.05, 1.57), '#c5352a'); k.add('steel', cyl(.03, .03, .5, 8), M(.18, 1.25, 1.3), '#4a4642'); k.box('paint', .4, .25, .6, 0, .5, .8, '#3a3f42'); for (const s of [-1, 1]) wheel(k, s * .5, .36, .75, .36, .17);
    for (const s of [-1, 1]) k.add('steel', tube([V3(s * .14, .85, .6), V3(s * .26, 1.0, -.1), V3(s * .34, 1.12, -.7)], .022, 6), null, '#c9372b');
    k.box('wood', 1.35, .06, 2.0, 0, .62, -2.0, '#b48a5a'); for (const s of [-1, 1]) { k.box('metal', .04, .34, 2.0, s * .67, .82, -2.0, '#3f6fa5'); wheel(k, s * .8, .32, -2.2, .32, .15); } k.box('metal', 1.35, .34, .04, 0, .82, -3.0, '#3f6fa5'); k.box('metal', 1.35, .34, .04, 0, .82, -1.0, '#3f6fa5'); k.box('wood', 1.1, .06, .35, 0, .95, -.95, '#6b4c33'); k.box('steel', .07, .07, 1.3, 0, .5, -.5, '#555');
    for (let i = 0; i < 4; i++) k.add('paint', ball(.32, 10, 8), M(-.3 + (i % 2) * .6, .86, -2.5 + (i / 2 | 0) * .8, 0, R(), 0, 1, .55, 1.15), ['#d8d2bd', '#c9c3ad'][i % 2]); k.solid(0, -.8, 1.7, 4.6);
  }

  // ===== 기와집 =====
  { const L = LOTS.hanok; k.in(M(-1, H(-1, -41), -42.4), k => {
      const W = 10.4, D = 4.4, p = .62, hh = 2.55, fz = D / 2; // 기단
      k.box('stone', W + 2.2, p + .4, D + 3.0, 0, p / 2 - .2, .3, '#cfc8ba'); k.floor(0, p, .3, W + 2.2, D + 3.0); for (const [y, z] of [[.2, 2.7], [.41, 2.35]]) { k.box('stone', 2.4, .21, .4, 0, y - .1, z + D / 2 - .55, '#d9d2c4'); k.floor(0, y, z + D / 2 - .55, 2.4, .4); }
      const xs = [-W / 2, -W / 2 + 2.6, 0, W / 2 - 2.6, W / 2], wood = '#8a6848';
      for (const x of xs) for (const z of [-fz, fz - .9, fz + .1]) { if (z === fz - .9 && x === 0) continue; k.box('wood', .22, hh, .22, x, p + hh / 2, z, wood); k.add('stone', cyl(.2, .26, .2, 8), M(x, p + .05, z), '#cfc8ba'); }
      for (const z of [-fz, fz + .1]) { k.box('wood', W + .5, .26, .2, 0, p + hh - .1, z, wood); k.add('wood', cyl(.11, .11, W + .6, 10), M(0, p + hh + .14, z, 0, 0, 1.57), '#8f6f50'); } for (const x of xs) k.box('wood', .18, .26, D + .3, x, p + hh - .1, 0, wood);
      // 방 두 칸 + 가운데 대청
      for (const s of [-1, 1]) { const x = s * (W / 2 - 1.3); k.box('plaster', 2.4, hh - .3, D - 1.1, x, p + hh / 2 - .05, -.45, '#f4eddc'); k.box('stone', 2.45, .5, .1, x, p + .25, fz - .86, '#b8ae9c'); for (const q of [-.42, .42]) paperDoor(k, x + q, p + 1.28, fz - .83, .8, 1.7); k.box('wood', 2.4, .1, .12, x, p + 2.2, fz - .85, wood); k.solid(x, -.45, 2.5, D - 1); win2(k, s * (W / 2 - .08), p + 1.5, -.6, s); }
      function win2(k, x, y, z, s) { paperDoor(k, x + s * .03, y, z, .9, .8, s * 1.5708); }
      k.box('wood', 5.2, .1, D - .2, 0, p + .42, -.05, '#c4a27a'); k.box('wood', W, .09, .95, 0, p + .42, fz - .42, '#bb9870'); k.box('stone', 5.1, .38, .08, 0, p + .19, fz + .02, '#5a5048'); k.floor(0, p + .47, -.05, 5.2, D - .2); k.floor(0, p + .47, fz - .42, W, .95); k.box('stone', 1.3, .24, .45, 0, p + .12, fz + .38, '#bdb5a5'); k.floor(0, p + .24, fz + .38, 1.3, .5);
      k.box('plaster', 5.2, hh - .5, .1, 0, p + hh / 2 + .1, -fz + .05, '#efe6d2'); k.solid(0, -fz, 5.4, .3); for (const x of [-1.3, 1.3]) for (const q of [-.4, .4]) k.box('wood', .76, 1.6, .06, x + q, p + 1.35, -fz + .13, '#7a4e2e'); for (const s of [-1, 1]) k.box('wood', .05, hh - .4, D - 1.2, s * 2.58, p + hh / 2, -.45, '#a77a50');
      // 대청 살림: 뒤주와 소반
      k.box('wood', 1.1, .75, .55, 1.7, p + .9, -fz + .55, '#5e3a22'); for (const x of [1.25, 2.15]) k.box('steel', .12, .12, .02, x, p + .95, -fz + .83, '#b08a3c'); k.add('gloss', lathe([[0, 0], [.09, 0], [.17, .12], [.15, .25], [.08, .3], [.09, .32], [0, .32]], 18), M(1.7, p + 1.28, -fz + .5), '#e8ebe6'); k.add('wood', cyl(.32, .32, .03, 12), M(-.4, p + .75, .3), '#6b3d22'); for (let i = 0; i < 4; i++) k.box('wood', .035, .27, .035, -.4 + Math.cos(i * 1.57 + .78) * .22, p + .6, .3 + Math.sin(i * 1.57 + .78) * .22, '#5a321c'); k.add('gloss', lathe([[0, 0], [.05, 0], [.09, .06], [.085, .06], [.045, .01], [0, .01]], 14), M(-.32, p + .765, .28), '#eef0ea'); k.add('gloss', lathe([[0, 0], [.06, 0], [.08, .08], [.03, .15], [.035, .17], [0, .17]], 14), M(-.5, p + .765, .36), '#c9d2c2');
      k.in(M(0, p + hh + .28, 0), k => giwa(k, { We: W / 2 + 1.35, D: D / 2 + 1.45, Rh: 2.25, Wr: W / 2 - .9, lift: .5, wallD: fz }));
      k.in(M(0, p + hh + .02, fz + .24), k => k.add('sign', new T.PlaneGeometry(1.5, .5), M(0, -.28, .05, .16), '#fff'));
      jars(k, 9.6, -3.4, 4, 4); for (const x of [-4.4, -3.7]) onggi(k, x, p, fz + 1.05, .7, '#5a3018');
    });
    // 별채(곳간)
    k.in(M(-11.8, H(-11.8, -38), -37.5, 0, Math.PI / 2), k => { const W = 5.6, D = 2.9, p = .35, hh = 2.1; k.box('stone', W + .8, p + .5, D + .9, 0, p / 2 - .25, 0, '#c9c1b2'); k.floor(0, p, 0, W + .8, D + .9); k.box('plaster', W, hh, D, 0, p + hh / 2, 0, '#e6d6b8'); k.solid(0, 0, W, D); for (const x of [-W / 2, -W / 6, W / 6, W / 2]) for (const z of [-D / 2, D / 2]) k.box('wood', .17, hh, .17, x, p + hh / 2, z, '#7d5f44'); for (const z of [-D / 2, D / 2]) k.box('wood', W + .3, .18, .19, 0, p + hh - .08, z, '#7d5f44'); for (const x of [-W / 3, 0, W / 3]) { k.box('wood', 1.5, 1.65, .07, x, p + .85, D / 2 + .03, '#8a603c'); for (let i = 1; i < 6; i++) k.box('wood', .012, 1.6, .02, x - .75 + i * .25, p + .85, D / 2 + .07, '#3c2818'); k.box('steel', .3, .05, .03, x, p + .9, D / 2 + .09, '#3c3834'); } k.in(M(0, p + hh + .12, 0), k => giwa(k, { We: W / 2 + .75, D: D / 2 + .85, Rh: 1.35, Wr: W / 2 - .5, lift: .25, wallD: D / 2 })); });
    // 대문
    k.in(M(-1, H(-1, -27), -27), k => { for (const x of [-1.25, 1.25]) { k.box('wood', .24, 2.35, .24, x, 1.15, 0, '#7d5f44'); k.add('stone', cyl(.2, .27, .22, 8), M(x, .05, 0), '#cfc8ba'); k.solid(x, 0, .35, .4); } k.box('wood', 2.9, .24, .24, 0, 2.3, 0, '#7d5f44'); k.box('wood', 2.4, .12, .2, 0, .06, 0, '#7d5f44'); for (const s of [-1, 1]) k.in(M(s * 1.12, 1.15, -.1, 0, s * 1.25), k => { k.box('wood', 1.1, 2.0, .06, -s * .55, 0, 0, '#86674a'); for (const y of [-.6, 0, .6]) k.box('wood', 1.1, .1, .05, -s * .55, y, -.05, '#6e4628'); k.add('steel', new T.TorusGeometry(.07, .012, 6, 14), M(-s * .95, .05, .06), '#33302c'); }); k.in(M(0, 2.5, 0), k => giwa(k, { We: 2.35, D: 1.25, Rh: .95, Wr: 1.7, v0: .55, lift: .22, wallD: .3 })); });
    stoneWall(L[0], L[3], -2.5, L[3], 1.45, 1); stoneWall(.5, L[3], L[2], L[3], 1.45, 1); stoneWall(L[2], L[3], L[2], L[1], 1.45, 1); stoneWall(L[2], L[1], L[0], L[1], 1.45, 1); stoneWall(L[0], L[1], L[0], L[3], 1.45, 1);
  }

  // ===== 정자 =====
  k.in(M(-19, H(-19, 16.2), 16.2), k => { const a = 1.75, y = .55, h = 2.3; for (const x of [-1, 1]) for (const z of [-1, 1]) { k.add('wood', cyl(.12, .13, h + y, 12), M(x * a, (h + y) / 2, z * a), '#8f6d4c'); k.add('stone', cyl(.2, .28, .3, 8), M(x * a, .05, z * a), '#cfc8ba'); k.round(x * a, z * a, .18); } k.box('wood', a * 2 + .35, .1, a * 2 + .35, 0, y - .05, 0, '#c08f5a'); for (let i = 0; i < 14; i++) k.box('wood', .255, .02, a * 2 + .3, -a + .03 + i * .266, y + .005, 0, i % 2 ? '#cb9b66' : '#c39059'); k.floor(0, y + .01, 0, a * 2 + .35, a * 2 + .35); k.box('stone', .9, .27, .45, a + .55, .13, 0, '#bdb5a5', 1.57); k.floor(a + .55, .27, 0, .5, .9);
    for (const s of [-1, 1]) for (const e of [0, 1]) { if (e && s > 0) continue; k.in(M(0, 0, 0, 0, e ? Math.PI / 2 : 0), k => { k.box('wood', a * 2, .07, .07, 0, y + .5, s * a, '#846346'); k.box('wood', a * 2, .05, .05, 0, y + .2, s * a, '#846346'); for (let i = 1; i < 10; i++) k.box('wood', .035, .5, .035, -a + i * a * .2, y + .25, s * a, '#846346'); k.solid(0, s * a, a * 2, .12); }); }
    for (const s of [-1, 1]) { k.box('wood', a * 2 + .5, .2, .16, 0, y + h - .1, s * a, '#846346'); k.box('wood', .16, .2, a * 2 + .5, s * a, y + h - .1, 0, '#846346'); } k.in(M(0, y + h + .1, 0), k => giwa(k, { We: 2.9, D: 2.9, Rh: 1.75, Wr: .85, v0: .3, lift: .42, wallD: a })); });
  // 나무 둘레 돌 단
  for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283, x = -11.5 + Math.cos(a) * 2.5, z = 15.5 + Math.sin(a) * 2.5; stones.push([M(x, H(x, z) + .12, z, 0, -a + 1.57, 0, .36, .24, .24), .75 + R() * .4, R()]); }

  // ===== 마을회관 =====
  k.in(M(21.5, H(20, -19), -19.4, 0, -Math.PI / 2 * 0), k => {
    const W = 9.5, D = 5.4, h = 3.1, p = .3; k.box('concrete', W + 1, p + .5, D + 2.2, 0, p / 2 - .25, .5, '#c4c0b5'); k.floor(0, p, .5, W + 1, D + 2.2); k.solid(0, 0, W, D); k.box('plaster', W, h, D, 0, p + h / 2, 0, '#fbf6ea'); k.box('brick', W + .06, 1, D + .06, 0, p + .5, 0, '#fff'); k.box('concrete', W + .5, .32, D + .5, 0, p + h + .1, 0, '#e4e0d6'); k.box('concrete', W + .2, .3, D + .2, 0, p + h + .36, 0, '#d4cfc3'); k.box('concrete', 3.2, .16, 1.5, -1.2, p + 2.55, D / 2 + .7, '#dcd8cc'); for (const x of [-2.6, .2]) { k.add('concrete', cyl(.1, .1, 2.5, 12), M(x, p + 1.25, D / 2 + 1.25), '#e4e0d6'); k.round(x, D / 2 + 1.25, .15); }
    k.box('glass', 1.9, 2.15, .05, -1.2, p + 1.1, D / 2 + .03, '#fff'); for (const x of [-.95, 0, .95]) k.box('steel', .07, 2.2, .1, -1.2 + x, p + 1.1, D / 2 + .05, '#b9bdbb'); k.box('steel', 1.95, .08, .1, -1.2, p + 2.2, D / 2 + .05, '#b9bdbb'); win(k, 2.6, p + 1.75, D / 2, 2.4, 1.2, { div: 3 }); win(k, -3.7, p + 1.75, D / 2, 1.2, 1.2, {}); for (const s of [-1, 1]) win(k, s * W / 2, p + 1.8, 0, 1.6, 1.1, { ry: s * 1.5708 }); k.add('hall', new T.PlaneGeometry(4.2, .62), M(-1.2, p + 2.98, D / 2 + .27), '#fff'); k.add('paint', box(4.3, .7, .05), M(-1.2, p + 2.98, D / 2 + .235), '#e9e6dc');
    // 태양광판과 확성기
    for (let i = 0; i < 4; i++) k.box('gloss', 1.5, .05, 1.9, -3 + i * 1.65, p + h + 1.05, -.6, '#14233f', 0, .45); for (let i = 0; i < 5; i++) k.box('steel', .06, 1, .06, -3.8 + i * 1.65, p + h + .8, -1.2, '#9a9e9e');
    k.in(M(W / 2 + 1.1, 0, D / 2 + .6), k => { k.add('steel', cyl(.06, .08, 6.2, 10), M(0, 3.1, 0), '#a8acac'); k.round(0, 0, .15); for (const a of [0, 1.6, 3.6]) k.in(M(0, 5.9, 0, 0, a), k => k.add('paint', lathe([[.03, 0], [.05, .1], [.09, .25], [.21, .42], [.2, .42], [.07, .25], [0, .1]], 16), M(0, 0, .05, 1.57), '#d9dcda')); });
    k.in(M(3.4, p, D / 2 + .55), k => { k.box('wood', 1.7, .06, .4, 0, .42, 0, '#c4a27a'); for (const x of [-.7, .7]) k.box('steel', .05, .42, .36, x, .2, 0, '#666'); });
  });

  // ===== 비닐하우스 =====
  for (const x of [45.5, 54]) k.in(M(x, H(50, -17), -17), k => { const r = 2.9, L = 15, hy = 2.75; const arc = (a, o = 0) => V3(-Math.cos(a) * (r + o), Math.pow(Math.sin(a), .8) * (hy + o), 0); for (let i = 0; i <= 12; i++) { const z = -L / 2 + L * i / 12, pts = []; for (let j = 0; j <= 14; j++) { const p = arc(j / 14 * Math.PI); p.z = z; pts.push(p); } k.add('steel', tube(pts, .022, 5), null, '#b9bfbf'); } for (const a of [.7, 1.57, 2.44]) { const p = arc(a); k.add('steel', cyl(.018, .018, L, 5), M(p.x, p.y, 0, 1.57), '#b9bfbf'); }
    k.add('vinyl', surf((a, b) => { const p = arc(a * Math.PI, .03); p.z = (b - .5) * L; p.y += Math.abs(Math.sin(b * 12 * Math.PI)) * -.03; return p; }, 24, 48), null, '#e6ecea'); for (const s of [-1, 1]) { const sh = new T.Shape(); for (let j = 0; j <= 20; j++) { const p = arc(j / 20 * Math.PI, .02); j ? sh.lineTo(p.x, p.y) : sh.moveTo(p.x, p.y); } k.add('vinyl', new T.ShapeGeometry(sh), M(0, 0, s * L / 2), '#dfe7e5'); } k.box('steel', .05, 2.1, .05, -.6, 1.05, L / 2 + .02, '#aab0b0'); k.box('steel', .05, 2.1, .05, .6, 1.05, L / 2 + .02, '#aab0b0'); k.box('steel', 1.2, .05, .05, 0, 2.1, L / 2 + .02, '#aab0b0'); for (const s of [-1, 1]) k.solid(s * r, 0, .2, L); k.solid(0, -L / 2, r * 2, .2); k.solid(-1.8, L / 2, 2.2, .2); k.solid(1.8, L / 2, 2.2, .2);
    for (const q of [-1.5, 0, 1.5]) { k.box('stone', .9, .3, L - 1, q, .06, 0, '#6b523a'); for (let i = 0; i < 26; i++) k.add('leafpot', lettuce, M(q + (R() - .5) * .25, .2, -L / 2 + .9 + i * .52, 0, R() * 6, 0, .62 + R() * .3), '#fff'); } });

  // ===== 버스 정류장 =====
  k.in(M(13.4, H(13.4, 71), 71, 0, -Math.PI / 2 + .06), k => { const W = 3.4, D = 1.6, h = 2.35; k.box('concrete', W + .5, .5, D + .8, 0, -.1, .15, '#c4c0b5'); k.floor(0, .15, .15, W + .5, D + .8); k.box('brick', W, h, .16, 0, .15 + h / 2, -D / 2, '#fff'); for (const s of [-1, 1]) { k.box('brick', .16, h, D * .85, s * W / 2, .15 + h / 2, -.1, '#fff'); k.solid(s * W / 2, -.1, .25, D * .9); } k.solid(0, -D / 2, W, .25); k.box('concrete', W + .7, .16, D + .8, 0, h + .23, .1, '#d8d4c8'); k.box('paint', W + .74, .26, .05, 0, h + .24, D / 2 + .52, '#2f6b52'); k.add('bus', new T.PlaneGeometry(W + .6, .24), M(0, h + .24, D / 2 + .55), '#fff'); k.box('wood', W - .5, .06, .42, 0, .6, -D / 2 + .36, '#bb9870'); for (const x of [-1.2, 1.2]) k.box('concrete', .16, .45, .36, x, .36, -D / 2 + .36, '#b8b4a8'); k.floor(0, .63, -D / 2 + .36, W - .5, .42); k.add('time', new T.PlaneGeometry(.75, 1), M(.95, 1.62, -D / 2 + .09), '#fff'); k.box('paint', .5, .02, .015, -.6, 1.7, -D / 2 + .09, '#a33'); 
    k.in(M(-2.5, 0, .9), k => { k.add('steel', cyl(.035, .035, 2.7, 8), M(0, 1.35, 0), '#c8cccc'); k.add('stop', new T.CircleGeometry(.3, 28), M(0, 2.55, .03), '#fff'); k.add('paint', cyl(.3, .3, .03, 28), M(0, 2.55, 0, 1.57), '#2a5d9a'); k.round(0, 0, .1); }); });
  // 마을 표지석
  k.in(M(4.5, H(4.5, 79.5), 79.5, 0, .32), k => { k.box('granite', 2.1, .35, 1.0, 0, .1, 0, '#d2ccbe'); let g = new T.IcosahedronGeometry(1, 9); const P = g.attributes.position; for (let i = 0; i < P.count; i++) { const v = V3().fromBufferAttribute(P, i), n = 1 + (fbm(v.x * 2 + 9, v.y * 2 + v.z * 2 + 9, 4) - .5) * .25; const q = 1 / Math.pow(Math.abs(v.x) ** 3.4 + Math.abs(v.y) ** 3.4 + Math.abs(v.z) ** 3.4, 1 / 3.4); let z = v.z * q * n * .3; if (z > .2) z = .2; P.setXYZ(i, v.x * q * n * .82, v.y * q * n * .95, z); } g = weld(g, .35); k.add('granite', g, M(0, 1.1, 0), '#d9d3c6'); k.add('name', new T.PlaneGeometry(.62, 1.6), M(0, 1.12, .204), '#fff'); k.solid(0, 0, 2.1, 1); });

  // ===== 다리 =====
  { const i = ROAD.reduce((b, p, j) => Math.abs(p.z - 30) < Math.abs(ROAD[b].z - 30) ? j : b, 0), p = ROAD[i], q = ROAD[i + 4], ry = Math.atan2(q.x - p.x, q.z - p.z); k.in(M(p.x, baseY(30), 30, 0, ry), k => { k.box('concrete', ROAD_W + .7, .4, 13, 0, -.16, 0, '#bdb8ab'); for (const s of [-1, 1]) { k.box('concrete', .24, .62, 13, s * (ROAD_W / 2 + .22), .26, 0, '#cbc6b9'); for (let z = -6; z <= 6; z += 3) k.box('concrete', .34, .72, .4, s * (ROAD_W / 2 + .22), .36, z, '#d6d1c4'); k.solid(s * (ROAD_W / 2 + .22), 0, .3, 13); } for (const z of [-3.6, 3.6]) k.box('concrete', ROAD_W + .4, 2.2, .5, 0, -1.3, z, '#a8a396'); k.floor(0, .1, 0, ROAD_W + .3, 13); }); }

  // ===== 전봇대와 전선 =====
  const poles = [[13.6, 95], [11.6, 77], [8.6, 58.5], [5.2, 40], [4, 21], [2.6, 3], [4.2, -14.5], [-5.2, -24.8]].map(([x, z], i) => {
    const y = H(x, z), h = 8.6; k.in(M(x, y, z), k => { k.add('concrete', cyl(.1, .17, h, 14), M(0, h / 2, 0), '#c9c6bd'); for (let j = 0; j < 6; j++) k.add('paint', cyl(.166, .17, .2, 14), M(0, .5 + j * .2, 0), j % 2 ? '#1f1f1f' : '#e5b81e'); k.round(0, 0, .22); k.box('steel', 1.7, .08, .08, 0, h - .5, .13, '#8f9494'); k.box('steel', 1.0, .07, .07, 0, h - 1.4, .13, '#8f9494'); for (const o of [-.75, 0, .75]) k.add('gloss', lathe([[0, 0], [.05, 0], [.06, .05], [.035, .07], [.055, .1], [.03, .16], [0, .17]], 10), M(o, h - .46, .13), '#e8e6e0');
      if (i === 5 || i === 1) { k.add('paint', cyl(.27, .27, .8, 18), M(.42, h - 2.2, 0), '#a9aeac'); k.add('paint', cyl(.29, .29, .05, 18), M(.42, h - 1.78, 0), '#969b99'); } if (i % 2 === 1) { const s = i === 7 ? 1 : -1; k.add('steel', tube([V3(0, 5.2, 0), V3(s * .7, 5.55, 0), V3(s * 1.35, 5.6, 0)], .028, 6), null, '#9aa0a0'); k.box('paint', .5, .08, .2, s * 1.5, 5.58, 0, '#c9cdcc'); k.box('bulb', .4, .03, .15, s * 1.5, 5.53, 0, '#f5f0e0'); } for (let j = 0; j < 5; j++) k.box('steel', .28, .02, .02, 0, 2.4 + j * .5, 0, '#888', (j % 2) * 1.57); });
    return { x, z, y: y + h, lamp: i % 2 === 1 ? V3(x + (i === 7 ? 1.5 : -1.5), y + 5.4, z) : null };
  });
  const wire = (a, b, sag, r = .011) => { const pts = []; for (let i = 0; i <= 14; i++) { const t = i / 14, p = a.clone().lerp(b, t); p.y -= sag * 4 * t * (1 - t); pts.push(p); } k.add('wire', tube(pts, r, 4), null, '#1c1d1f'); };
  for (let i = 1; i < poles.length; i++) { const a = poles[i - 1], b = poles[i]; for (const o of [-.75, 0, .75]) wire(V3(a.x + o, a.y - .3, a.z + .13), V3(b.x + o, b.y - .3, b.z + .13), .55); wire(V3(a.x + .3, a.y - 1.4, a.z), V3(b.x + .3, b.y - 1.4, b.z), .75, .02); wire(V3(a.x - .3, a.y - 1.4, a.z), V3(b.x - .3, b.y - 1.4, b.z), .85, .014); }
  const P5 = poles[5]; wire(V3(P5.x, P5.y - 1.4, P5.z), V3(14.2, H(18, 4) + 3.4, 3.4), .5); wire(V3(P5.x, P5.y - 1.4, P5.z), V3(-15, H(-19, -5) + 3.3, -7), .7); wire(V3(poles[6].x, poles[6].y - 1.4, poles[6].z), V3(16.8, H(20, -19) + 3.6, -17), .4); wire(V3(poles[7].x, poles[7].y - 1.4, poles[7].z), V3(-5, H(-1, -41) + 3.5, -40), .7);

  // ===== 들판의 것들 =====
  // 허수아비
  for (const [x, z, a, c1, c2] of [[-14, 52, .5, '#a03a34', '#3e5a80'], [22, 50, -2.4, '#d9c04a', '#6a4a6a'], [48, 8, -1.2, '#4b7a5a', '#c9a04a']]) k.in(M(x, H(x, z), z, 0, a, .04), k => { k.add('wood', cyl(.035, .04, 2.3, 7), M(0, 1.15, 0), '#a98458'); k.add('wood', cyl(.03, .03, 1.7, 7), M(0, 1.5, 0, 0, 0, 1.57), '#a98458'); k.add('paint', lathe([[.3, 0], [.27, .3], [.24, .62], [.1, .72], [0, .72]], 12), M(0, .95, 0), c1); for (const s of [-1, 1]) { k.add('paint', cyl(.075, .13, .62, 8), M(s * .5, 1.5, 0, 0, 0, s * 1.5), c1); k.add('paint', ball(.07, 8, 6), M(s * .85, 1.5, 0), '#e6e0d0'); } k.add('paint', cyl(.32, .36, .5, 10), M(0, .72, 0), c2); k.add('paint', ball(.17, 14, 12), M(0, 1.86, 0, 0, 0, 0, 1, 1.12, 1), '#e9d9b8'); k.add('wood', lathe([[.36, 0], [.17, .07], [.14, .2], [0, .24]], 16), M(0, 1.97, 0, .08), '#d9b46a'); k.add('face', new T.PlaneGeometry(.24, .24), M(0, 1.86, .176), '#fff'); });
  // 추수 끝난 논: 그루터기와 볏짚 두루마리
  { const f = FIELDS.find(f => f[4] === 'stubble'), st = new T.InstancedMesh((() => { const g = new Kit(); for (let i = 0; i < 6; i++) g.add('a', new T.PlaneGeometry(.014, .16), M(Math.cos(i) * .035, .06, Math.sin(i) * .035, (R() - .5) * .5, i * 1.1, (R() - .5) * .5), '#cdb06a'); return g.geo('a'); })(), mats.paint, 9000); let n = 0; for (let z = f[1] + .5; z < f[3] - .4 && n < 9000; z += .34) for (let x = f[0] + .5; x < f[2] - .4 && n < 9000; x += .30) { if (R() < .12) continue; const X = x + (R() - .5) * .06; st.setMatrixAt(n++, M(X, H(X, z) - .01, z, 0, R() * 3, 0, .8 + R() * .6)); } st.count = n; st.receiveShadow = true; scene.add(st);
    for (const [x, z, a] of [[26, 70, .3], [31.5, 73, 1.2], [38, 68, -.4], [44, 78, .9], [29, 80, 2]]) k.in(M(x, H(x, z), z, 0, a), k => { const r = .72, g = cyl(r, r, 1.25, 30), q = [[0, -.62], [r * .9, -.62], [r, -.54], [r * 1.015, -.2], [r * .995, 0], [r * 1.015, .25], [r, .54], [r * .9, .62], [0, .62]]; k.add('gloss', lathe(q.map(p => [p[0], p[1]]), 32), M(0, r - .03, 0, 0, 0, 1.5708), '#e9ebe6'); k.solid(0, 0, 1.3, 1.3); }); }
  // 밭: 배추와 고추
  { const f = FIELDS.find(f => f[4] === 'veg'), n = 6; for (let i = 0; i < n; i++) { const x = f[0] + 1 + i * 1.45, L = f[3] - f[1] - 1.4, z = (f[1] + f[3]) / 2; k.add('stone', surf((a, b) => V3(x + (a - .5) * .95, H(x, z) + Math.sin(a * Math.PI) * .27 * Math.min(1, Math.sin(b * Math.PI) * 9) - .05, z + (b - .5) * L), 8, 20, 1, 6), null, i < 3 ? '#8a6a4a' : '#33302c'); for (let j = 0; j < (i < 3 ? 23 : 20); j++) { const zz = z - L / 2 + .4 + j * (L - .8) / (i < 3 ? 22 : 19); if (i < 3) k.add('leafpot', lettuce, M(x + (R() - .5) * .08, H(x, z) + .15, zz, 0, R() * 6, 0, 1.0 + R() * .3), '#fff'); else { k.add('leafpot', pepper, M(x, H(x, z) + .15, zz, 0, R() * 6, 0, .9 + R() * .3), '#fff'); if (j % 4 === 0) k.add('steel', cyl(.012, .012, 1.3, 5), M(x + .05, H(x, z) + .7, zz), '#7d8a86'); } } } }

  // ---- 돌 인스턴스 ----
  { let g = new T.BoxGeometry(2, 2, 2, 2, 2, 2); const P = g.attributes.position; for (let i = 0; i < P.count; i++) { const v = V3().fromBufferAttribute(P, i), q = 1 / Math.pow(Math.abs(v.x) ** 3 + Math.abs(v.y) ** 3 + Math.abs(v.z) ** 3, 1 / 3), n = .92 + fbm(v.x * 2 + 5, v.y * 2 + v.z * 3 + 5, 2) * .22; P.setXYZ(i, v.x * q * n * .85, v.y * q * n * .85, v.z * q * n * .85); } g = weld(g, .3); const m = new T.InstancedMesh(g, mats.rock, stones.length), c = new T.Color(); stones.forEach(([x, b, h], i) => { m.setMatrixAt(i, x); m.setColorAt(i, c.setRGB(b * (1 + h * .12), b * (.97 + h * .05), b * (1 - h * .14))); }); m.castShadow = m.receiveShadow = true; scene.add(m); }

  // ---- 글씨 재질 ----
  const label = (w, h, d, o = {}) => patch(new T.MeshStandardMaterial({ map: canvasTex(w, h, d), roughness: .8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, ...o }));
  const M2 = { ...mats, wire: patch(new T.MeshLambertMaterial({ vertexColors: true })) };
  M2.sign = label(384, 128, (g, w, h) => { g.fillStyle = '#17130f'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a8803c'; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = '#efe7d2'; g.font = `700 78px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('달 래 당', w / 2, h / 2 + 4); });
  M2.hall = label(1024, 150, (g, w, h) => { g.fillStyle = '#f3f0e6'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f4f86'; g.font = `700 104px ${SANS}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('달래마을회관', w / 2, h / 2 + 4); });
  M2.bus = label(1024, 64, (g, w, h) => { g.fillStyle = '#2f6b52'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4f2e8'; g.font = `700 44px ${SANS}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('달래마을 입구', w / 2, h / 2 + 2); });
  M2.stop = label(256, 256, (g, w, h) => { g.fillStyle = '#2a5d9a'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(68, 52, 120, 100, 14); g.fill(); g.fillStyle = '#2a5d9a'; g.fillRect(82, 68, 92, 38); g.fillStyle = '#fff'; g.beginPath(); g.arc(94, 158, 11, 0, 7); g.arc(162, 158, 11, 0, 7); g.fill(); g.font = `700 40px ${SANS}`; g.textAlign = 'center'; g.fillText('버스', w / 2, 210); });
  M2.time = label(384, 512, (g, w, h) => { g.fillStyle = '#f6f3e9'; g.fillRect(0, 0, w, h); g.fillStyle = '#23573f'; g.fillRect(0, 0, w, 84); g.fillStyle = '#fff'; g.font = `700 42px ${SANS}`; g.textAlign = 'center'; g.fillText('버스 시간표', w / 2, 57); g.fillStyle = '#222'; g.font = `400 34px ${SANS}`; ['06:40', '08:10', '11:30', '14:00', '16:50', '19:20'].forEach((t, i) => { g.textAlign = 'left'; g.fillText(t, 60, 146 + i * 54); g.textAlign = 'right'; g.fillText(i % 2 ? '장터' : '읍내', w - 60, 146 + i * 54); g.fillStyle = '#ccc6b4'; g.fillRect(40, 160 + i * 54, w - 80, 2); g.fillStyle = '#222'; }); g.font = `400 24px ${SANS}`; g.textAlign = 'center'; g.fillStyle = '#a03028'; g.fillText('막차를 놓치지 마세요', w / 2, 488); });
  M2.name = label(256, 660, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#23211e'; g.font = `700 148px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';['달', '래', '마', '을'].forEach((c, i) => g.fillText(c, w / 2, 90 + i * 160)); }, { transparent: true });
  M2.face = label(128, 128, (g) => { g.strokeStyle = '#2a211a'; g.lineWidth = 6; g.lineCap = 'round'; for (const x of [40, 88]) { g.beginPath(); g.arc(x, 56, 10, 3.5, 5.9); g.stroke(); } g.beginPath(); g.arc(64, 70, 24, .4, 2.7); g.stroke(); }, { transparent: true });
  M2.leafpot = patch(new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide }), { fNormal: `normal=normalize(normalize(vNormal)+(viewMatrix*vec4(uL,0.)).xyz*.5);` });

  // 담벼락 벽화 (주황 지붕 집, 길 쪽)
  { const w = 7.4, tex = canvasTex(1536, 300, mural), m = new T.Mesh(new T.PlaneGeometry(w, 1.42), patch(new T.MeshStandardMaterial({ map: tex, normalMap: tx.plaster.normalMap, roughness: .95 }))); const L = LOTS.orange; m.position.set(L[2] + .095, H(L[2], -9) + .74, -8.4); m.rotation.y = Math.PI / 2; m.receiveShadow = true; scene.add(m); }

  k.flush(scene, M2, ['vinyl', 'wire', 'name', 'sign', 'hall', 'bus', 'stop', 'time', 'face']);
  return { solids: k.solids, floors: k.floors, lamps: poles.filter(p => p.lamp).map(p => p.lamp), chimney: V3(18.5 - 5.3 - .22, H(18, 4) + 3.6, 1.0) };
}

function mural(g, w, h) {
  const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#a9cfe0'); q.addColorStop(1, '#f3e8cc'); g.fillStyle = q; g.fillRect(0, 0, w, h); const r = rng(3);
  for (const [y, c, a] of [[150, '#8db59a', 34], [190, '#6fa07a', 26], [226, '#e3bf57', 10]]) { g.fillStyle = c; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 12) g.lineTo(x, y + Math.sin(x * .006 + y) * a + Math.sin(x * .017 + y) * a * .4); g.lineTo(w, h); g.fill(); }
  g.fillStyle = '#e86a3a'; g.beginPath(); g.arc(1290, 78, 40, 0, 7); g.fill(); g.fillStyle = '#fff'; for (const [x, y] of [[210, 60], [760, 48], [1060, 92]]) { g.beginPath(); g.ellipse(x, y, 54, 17, 0, 0, 7); g.ellipse(x - 26, y + 9, 34, 13, 0, 0, 7); g.fill(); }
  for (let i = 0; i < 46; i++) { const x = 20 + i / 46 * (w - 30) + r() * 18, y = 150 + r() * 80, s = 14 + r() * 13, c = ['#e0578f', '#f6f0f4', '#b83272', '#f2a9c6'][r() * 4 | 0]; g.strokeStyle = '#4f7d3e'; g.lineWidth = 4; g.beginPath(); g.moveTo(x, h); g.quadraticCurveTo(x + (r() - .5) * 30, (y + h) / 2, x, y); g.stroke(); g.fillStyle = c; for (let j = 0; j < 8; j++) { const a = j / 8 * 6.283; g.beginPath(); g.ellipse(x + Math.cos(a) * s * .62, y + Math.sin(a) * s * .62, s * .5, s * .27, a, 0, 7); g.fill(); } g.fillStyle = '#eab52c'; g.beginPath(); g.arc(x, y, s * .26, 0, 7); g.fill(); }
  g.strokeStyle = g.fillStyle = '#c8321f'; for (const [x, y, a] of [[420, 96, .3], [900, 118, -.4], [640, 84, .1]]) { g.save(); g.translate(x, y); g.rotate(a); g.lineWidth = 6; g.beginPath(); g.moveTo(-30, 0); g.lineTo(24, 0); g.stroke(); g.beginPath(); g.arc(28, 0, 7, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.75)'; for (const [u, v] of [[8, -17], [8, 17], [-4, -15], [-4, 15]]) { g.beginPath(); g.ellipse(u, v, 6, 17, 0, 0, 7); g.fill(); } g.restore(); g.fillStyle = '#c8321f'; }
  g.globalAlpha = .05; g.fillStyle = '#5a4a34'; for (let i = 0; i < 60; i++) g.fillRect(r() * w, r() * h * .4, 2 + r() * 5, 60 + r() * 200); g.globalAlpha = 1;
}
// 배추 / 고추 포기
const lettuce = (() => { const k = new Kit(), r = rng(8); for (let l = 0; l < 3; l++) for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283 + l * .4 + r() * .3, s = [.27, .22, .15][l], t = [.45, .95, 1.3][l]; k.in(M(0, 0, 0, 0, a), k => k.add('a', surf((u, v) => { const x = (u - .5) * s * 1.25 * Math.sin(Math.PI * (.14 + v * .78)), q = v * s; return V3(x, Math.sin(t) * q + Math.sin(u * 14) * .008 * v + Math.abs(u - .5) * .08, Math.cos(t) * q + .02 - v * v * .05 * l); }, 6, 4), null, ['#5f8a34', '#86ad48', '#b9cf74'][l])); } return k.geo('a'); })();
const pepper = (() => { const k = new Kit(), r = rng(18); k.add('a', cyl(.008, .012, .5, 5), M(0, .25, 0), '#5c7a34'); for (let i = 0; i < 26; i++) { const a = r() * 6.28, y = .22 + r() * .5, o = .06 + r() * .2; k.add('a', surf((u, v) => V3((u - .5) * .06 * Math.sin(Math.PI * (.05 + v * .9)), -v * v * .04, v * .13), 2, 3), M(Math.cos(a) * o * .5, y, Math.sin(a) * o * .5, 0, -a + 1.57), i % 3 ? '#4b6f2c' : '#6a8a38'); if (i % 3 === 0) k.add('a', cyl(.011, .003, .1, 5), M(Math.cos(a) * o * .8, y - .07, Math.sin(a) * o * .8), i % 2 ? '#b41f14' : '#c93a1a'); } return k.geo('a'); })();
