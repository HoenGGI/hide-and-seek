// 풀, 벼, 나무, 코스모스, 억새
import * as T from 'three';
import { U, FNOISE, patch, rng, lerp, clamp, smooth, tube, box, ball, cyl, surf, weld, Kit, M, V3, fbm } from './util.js';
import { S, N, H, heightTex, maskTex, maskAt, FIELDS, ROAD, STREAM, hillAmount, streamDist, roadDist, WATER_Y } from './world.js';

const LEAF_N = k => `normal=normalize(normalize(vNormal)+(viewMatrix*vec4(uL,0.)).xyz*${k});`;
const BACKLIT = `{float b=pow(max(dot(normalize(vWp-uCam),uL),0.),3.);reflectedLight.directDiffuse*=1.+b*1.6;}`;
const strip = (pts, w0, w1) => { // 휘어지는 납작한 잎
  const p = [], uv = [], ix = []; pts.forEach((q, i) => { const t = i / (pts.length - 1), w = lerp(w0, w1, t), s = q.side; p.push(q.x - s.x * w, q.y, q.z - s.z * w, q.x + s.x * w, q.y, q.z + s.z * w); uv.push(0, t, 1, t); if (i) { const k = i * 2; ix.push(k - 2, k - 1, k, k - 1, k + 1, k); } });
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new T.Float32BufferAttribute(p.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(ix); return g;
};
const blade = (x, z, a, h, lean, w, seg = 3, droop = 0) => { const pts = []; for (let i = 0; i <= seg; i++) { const t = i / seg, o = lean * t * t; const p = V3(x + Math.cos(a) * o, h * (t - droop * t * t * t), z + Math.sin(a) * o); p.side = { x: -Math.sin(a), z: Math.cos(a) }; pts.push(p); } return strip(pts, w, w * .12); };

// 끝까지 굵기가 같은 꽃대
const stalk = (a, h, o, w) => { const pts = []; for (let i = 0; i <= 3; i++) { const t = i / 3, p = V3(Math.cos(a) * o * t * t, h * t, Math.sin(a) * o * t * t); p.side = { x: -Math.sin(a), z: Math.cos(a) }; pts.push(p); } return strip(pts, w, w * .8); };

// 카메라를 따라다니며 무한히 깔리는 풀/벼
function carpet(scene, tx, geo, { L, count, grid, rice }) {
  const r = rng(rice ? 4 : 2), off = [], n = Math.floor(Math.sqrt(count));
  if (grid) for (let i = 0; i < n * n; i++) off.push(((i % n) + .5 + (r() - .5) * .25) / n, ((i / n | 0) + .5 + (r() - .5) * .3) / n, r(), r());
  else for (let i = 0; i < count; i++) off.push(r(), r(), r(), r());
  if (grid) { for (let i = off.length / 4 - 1; i > 0; i--) { const j = r() * (i + 1) | 0; for (let k = 0; k < 4; k++)[off[i * 4 + k], off[j * 4 + k]] = [off[j * 4 + k], off[i * 4 + k]]; } }
  const g = new T.InstancedBufferGeometry(); g.index = geo.index; for (const k of ['position', 'normal', 'uv', 'color']) g.setAttribute(k, geo.attributes[k]);
  g.setAttribute('aO', new T.InstancedBufferAttribute(new Float32Array(off), 4)); g.instanceCount = off.length / 4;
  const uLn = { value: L };
  const m = new T.Mesh(g, patch(new T.MeshLambertMaterial({ side: T.DoubleSide, vertexColors: true }), {
    uniforms: { uHt: { value: heightTex }, uMask: { value: maskTex }, uNoise: { value: tx.noise }, uLn },
    vPars: 'attribute vec4 aO;uniform sampler2D uHt,uMask,uNoise;uniform vec2 uC;uniform float uLn,uTime,uWind;uniform vec3 uCam;varying float vT;varying vec3 vTint;',
    vBegin: /*glsl*/`{
      vec2 p=uC+mod(aO.xy*uLn-uC,uLn)-uLn*.5;
      vec2 hu=((p/${S}.+.5)*${N - 1}.+.5)/${N}.; float gy=texture2D(uHt,hu).r; vec3 mk=texture2D(uMask,p/${S}.+.5).rgb;
      vec4 nz=texture2D(uNoise,p*.045); float ds=distance(p,uC);
      float k=(1.-smoothstep(uLn*.34,uLn*.49,ds))*step(max(abs(p.x),abs(p.y)),${S / 2 - 1}.);
      ${rice ? 'k*=step(.6,mk.g)*step(.6,mk.b)*(.88+nz.g*.22)*step(uC.x-1e5,p.x);'
        : `float dn=1.-max(mk.r*1.25,max(mk.g,mk.b)); float near_=smoothstep(.0,.5,dn);
         k*=step(aO.z*.8+.1,dn)*(.55+nz.r*.8)*mix(.6,1.,near_)*(.7+aO.w*.6); k*=1.-.75*smoothstep(5.,14.,gy); k*=smoothstep(${WATER_Y - .02},${WATER_Y + .25},gy)*(1.+.7*smoothstep(-.1,-.7,gy));`}
      float an=aO.w*6.2832; ${rice ? '' : ''} mat2 ro=mat2(cos(an),sin(an),-sin(an),cos(an));
      vec3 t=position*k; t.xz=ro*t.xz; float hh=position.y; vT=clamp(hh/${rice ? '.95' : '.28'},0.,1.);
      vec4 w1=texture2D(uNoise,p*.03-uTime*vec2(.045,.02)); float g1=(w1.r-.35)*uWind; float fl=sin(uTime*3.2+p.x*1.7+p.y*2.3+aO.z*6.)*.06*uWind;
      t.xz+=vec2(.86,.38)*(g1*${rice ? '.34' : '.30'}+fl)*vT*vT*k*${rice ? '1.' : '.7'};
      transformed=t+vec3(p.x,gy-.02,p.y);
      vTint=${rice ? 'mix(vec3(.72,.92,.62),vec3(1.12,1.02,.82),smoothstep(.2,.75,nz.r))*(.86+aO.z*.26)*(1.+g1*.5)' : 'mix(vec3(.70,.92,.62),vec3(1.16,1.06,.72),smoothstep(.3,.8,nz.r*.7+aO.z*.35))*(.8+aO.z*.4)*(1.+g1*.35)'};
    }`,
    vNormal: `objectNormal=normalize(vec3(0.,1.,0.)+uL*.75);`.replace('uL', 'uL') + '',
    fPars: 'varying float vT;varying vec3 vTint;', fColor: `diffuseColor.rgb*=vTint*mix(${rice ? '.22' : '.55'},1.18,vT);`,
    fNormal: 'normal=normalize(vNormal);', fLight: BACKLIT,
  }));
  // uL 은 버텍스에서도 필요
  const ob = m.material.onBeforeCompile; m.material.onBeforeCompile = s => { ob(s); s.vertexShader = s.vertexShader.replace('attribute vec4 aO;', 'uniform vec3 uL;attribute vec4 aO;'); };
  m.frustumCulled = false; m.receiveShadow = true; scene.add(m); return { mesh: m, max: off.length / 4, uLn };
}

function merged(fn) { const k = new Kit(); fn(k); return k.geo('a'); }

// ---- 나무 ----
// 가지를 뻗고 끝에 잎 카드를 단다. 잎 법선은 수관 중심에서 바깥으로 → 부드러운 덩어리감
function tree({ seed, h, r0, levels, kids, spread, leafS, cards, col, bend = .25, up = .15, first = .35, ratio = .68, flat = 1, seg = 7, lean = 0, root = 1.5, dens = 3, pine, lite }) {
  const R = rng(seed), wood = new Kit(), tips = [];
  const rv = s => V3((R() - .5) * s, (R() - .5) * s, (R() - .5) * s);
  const grow = (p, d, len, r, lv) => {
    const n = lite ? (lv === levels ? 4 : 1) : lv === levels ? 7 : 4, pts = [p.clone()], rad = [r * (lv === levels ? root : 1)], dir = d.clone(); let q = p.clone();
    for (let i = 1; i <= n; i++) { dir.add(rv(bend)); dir.y += up * (lv < levels ? 1 : .2); if (pine && lv < levels) dir.y *= .5; dir.normalize(); q = q.clone().addScaledVector(dir, len / n); pts.push(q); rad.push(r * lerp(1, lv ? .55 : .2, i / n)); }
    if (r > .005) wood.add('a', tube(pts, rad, lite ? (lv === levels ? 5 : 3) : lv === levels ? seg + 3 : lv > 1 ? seg : 4, Math.max(1, Math.round(r * 6))));
    if (lv <= 1) for (let i = 0; i < dens; i++) tips.push(pts[Math.max(1, Math.round((i + 1) / dens * n))].clone().add(rv(leafS * .5)));
    if (lv > 0) { const c = kids[levels - lv]; let a0 = R() * 6.28; for (let i = 0; i < c; i++) { const t = lerp(lv === levels ? first : .3, 1, (i + .6) / c), k = Math.min(n - 1, t * n | 0), b = pts[k].clone().lerp(pts[k + 1], t * n - k > 1 ? 1 : t * n - k); a0 += 2.4 + R() * .5; const side = V3(Math.cos(a0), 0, Math.sin(a0)), nd = dir.clone().multiplyScalar(lv === levels ? .35 : .55).addScaledVector(side, spread).normalize(); grow(b, nd, len * ratio * (.8 + R() * .35), Math.max(rad[k] * .56, .01), lv - 1); } }
  };
  grow(V3(0, -.15, 0), V3(lean, 1, lean * .4).normalize(), h, r0, levels);
  const c = V3(); tips.forEach(t => c.add(t)); c.multiplyScalar(1 / tips.length); let mr = 0; tips.forEach(t => mr = Math.max(mr, t.distanceTo(c)));
  const p = [], nn = [], uv = [], cc = [], ix = [], C = new T.Color(), C2 = new T.Color(col[1]);
  const E = new T.Euler(), Q = new T.Quaternion();
  for (const t of tips) for (let i = 0; i < cards; i++) {
    E.set(flat < 1 ? -1.57 + (R() - .5) * 1.5 : R() * 6.28, R() * 6.28, R() * 6.28, 'YXZ'); Q.setFromEuler(E); const s = leafS * (.7 + R() * .6), o = t.clone().add(rv(leafS * .7).multiply(V3(1, flat, 1))), k = p.length / 3;
    const d = o.clone().sub(c).multiplyScalar(1 / mr), dl = d.length(), shade = lerp(.62, 1.08, smooth(.15, 1, dl)) * lerp(.86, 1.05, smooth(-.7, .6, d.y)); C.set(col[0]).lerp(C2, clamp(R() * .6 + fbm(o.x * .5 + 9, o.z * .5 + o.y * .4 + 9, 2) * .7 - .25)).multiplyScalar(shade * (.85 + R() * .3));
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const v = V3(a * s * .5, b * s * .5, 0).applyQuaternion(Q); const nx = d.clone().multiplyScalar(1.1).addScaledVector(v, .35 / s).add(V3(0, .28, 0)).normalize(); p.push(o.x + v.x, o.y + v.y, o.z + v.z); nn.push(nx.x, nx.y, nx.z); uv.push(a * .5 + .5, b * .5 + .5); cc.push(C.r, C.g, C.b); }
    ix.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nn, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new T.Float32BufferAttribute(cc, 3)); g.setIndex(ix);
  return { wood: wood.geo('a'), leaf: g, tips, c, mr };
}

export function makePlants(scene, tx, mats, solids) {
  const R = rng(77);
  const leafMat = (map, sway) => patch(new T.MeshLambertMaterial({ map, side: T.DoubleSide, vertexColors: true, alphaTest: .32, alphaToCoverage: true }), {
    vPars: 'uniform float uTime,uWind;',
    vBegin: `{vec3 o=vec3(0.);
#ifdef USE_INSTANCING
o=instanceMatrix[3].xyz;
#endif
float a=uTime*1.1+o.x*.3+o.z*.2;float q=position.y*.12;transformed.xz+=vec2(sin(a+q),cos(a*.8+q))*${sway}*smoothstep(1.,9.,position.y)*uWind;transformed+=sin(uTime*vec3(3.1,3.7,2.9)+position.yzx*5.+o.x)*.022*uWind;}`,
    fNormal: LEAF_N('.55'), fLight: BACKLIT,
  });
  mats.leaf = leafMat(tx.leaf, '.10'); mats.needle = leafMat(tx.needle, '.06');
  const place = (t, leafM, list, shadow = true, wood = mats.bark) => {
    for (const [geo, mat] of [[t.wood, wood], [t.leaf, leafM]]) { const m = new T.InstancedMesh(geo, mat, list.length); list.forEach((q, i) => m.setMatrixAt(i, M(q.x, q.y ?? H(q.x, q.z), q.z, 0, q.a ?? 0, 0, q.s ?? 1, (q.s ?? 1) * (q.sy ?? 1), q.s ?? 1))); if (mat === leafM && list[0].c) list.forEach((q, i) => m.setColorAt(i, new T.Color(q.c))); m.castShadow = shadow; m.receiveShadow = true; m.computeBoundingSphere(); scene.add(m); }
  };

  // 마을 어귀 느티나무
  const zel = tree({ seed: 12, h: 6.2, r0: .62, levels: 4, kids: [7, 5, 4, 3], spread: .95, leafS: 1.25, cards: 3, col: ['#5f7a2c', '#a8973a'], first: .38, ratio: .74, bend: .3, up: .10, seg: 8, root: 1.7, dens: 2 });
  place(zel, mats.leaf, [{ x: -11.5, z: 15.5, a: .6, s: 1 }]); solids.push({ x: -11.5, z: 15.5, r: 1 });

  // 감나무: 잎이 성글고 감이 달린다
  const per = tree({ seed: 41, h: 2.6, r0: .15, levels: 3, kids: [5, 4, 3], spread: 1, leafS: .62, cards: 2, col: ['#6d7a30', '#b8702c'], first: .5, ratio: .76, bend: .5, up: .12, dens: 2 });
  const perAt = [{ x: 25.5, z: 11, a: 1, s: 1.15 }, { x: -28.2, z: -11.5, a: 3, s: 1 }, { x: 10.6, z: -30.5, a: 5, s: 1.2 }, { x: 33, z: -9, a: 2, s: .95 }];
  place(per, mats.leaf, perAt); perAt.forEach(p => solids.push({ x: p.x, z: p.z, r: .3 }));
  { const f = per.tips.filter((_, i) => i % 5 === 0), g = merged(k => { k.add('a', ball(.052, 10, 8), M(0, 0, 0, 0, 0, 0, 1, .86, 1), '#e8650f'); k.add('a', cyl(.034, .03, .014, 5), M(0, .043, 0), '#5a6a24'); }); const m = new T.InstancedMesh(g, mats.gloss, f.length * perAt.length); let i = 0; for (const q of perAt) for (const t of f) { const v = t.clone().applyMatrix4(M(q.x, H(q.x, q.z), q.z, 0, q.a, 0, q.s)); m.setMatrixAt(i++, M(v.x, v.y - .12, v.z, 0, R() * 6, 0, .9 + R() * .5)); } m.castShadow = true; scene.add(m); }

  // 소나무 (굽은 붉은 줄기, 납작한 수관)
  const pineO = { h: 7.5, r0: .24, levels: 2, kids: [9, 5], spread: 1.25, leafS: 1.15, cards: 4, col: ['#3c5a2a', '#6a7a3a'], first: .5, ratio: .36, bend: .34, up: .10, flat: .35, root: 1.25, dens: 3, pine: true };
  const pines = [tree({ ...pineO, seed: 5, lean: .28 }), tree({ ...pineO, seed: 17, h: 9, lean: -.2 })];
  const pl = [[{ x: 11, z: -47.5, a: 1, s: 1 }, { x: -20.5, z: -46, a: 2.5, s: 1.1 }, { x: 19, z: -45, a: 5, s: 1.15 }, { x: -24, z: -28, a: 1.7, s: .95 }], [{ x: -13, z: -53, a: 0, s: 1.05 }, { x: 4, z: -55, a: 4, s: 1 }, { x: 22, z: -35, a: 3, s: .95 }, { x: -21, z: -37, a: 5.5, s: 1 }]];
  pines.forEach((p, i) => { place(p, mats.needle, pl[i], true, mats.pinebark); pl[i].forEach(q => solids.push({ x: q.x, z: q.z, r: .4 })); });

  // 산의 숲: 가벼운 나무 세 종류를 잔뜩
  const lowB = tree({ seed: 61, h: 2.6, r0: .2, levels: 1, kids: [9], spread: 1.1, leafS: 2.9, cards: 6, col: ['#55702c', '#93903a'], first: .3, ratio: .8, seg: 3, dens: 1, bend: .3, up: .3, lite: true });
  const lowC = tree({ seed: 68, h: 3.6, r0: .2, levels: 1, kids: [9], spread: .9, leafS: 2.7, cards: 6, col: ['#5e762e', '#b0782e'], first: .2, ratio: .62, seg: 3, dens: 1, bend: .3, up: .35, lite: true });
  const lowP = tree({ ...pineO, seed: 73, h: 6, levels: 1, kids: [12], first: .32, spread: 1.6, ratio: .36, cards: 5, leafS: 2.3, dens: 1, seg: 3, lite: true });
  const sets = [[], [], [], [], [], []]; const inLot = (x, z) => { const m = maskAt(x, z); return m[0] > .1 || m[1] > .1 || m[2] > .1; };
  for (let i = 0; i < 40000; i++) {
    const a = R() * 6.283, rr = 55 + Math.pow(R(), .8) * 265, x = Math.cos(a) * rr, z = Math.sin(a) * rr * 1.0; const m = hillAmount(x, z);
    if (m < 1.5 || inLot(x, z) || streamDist(x, z) < 9 || roadDist(x, z) < 6) continue; if (sets.reduce((s, q) => s + q.length, 0) > 3600) break;
    const near = Math.hypot(x, z) < 100, k = R() + (fbm(x * .02 + 5, z * .02 + 5, 2) - .5) * 1.4, t = k < .38 ? 2 : k < .8 ? 0 : 1; const c = new T.Color().setHSL(.2 + R() * .06 - (t === 1 ? .08 * R() : 0), .1, .62 + R() * .3);
    sets[t + (near ? 0 : 3)].push({ x, z, a: R() * 6.28, s: .85 + R() * .75, sy: .9 + R() * .35, c });
    if (near) solids.push({ x, z, r: .35 });
  }
  sets.forEach((l, i) => l.length && place([lowB, lowC, lowP][i % 3], i % 3 === 2 ? mats.needle : mats.leaf, l, i < 3, i % 3 === 2 ? mats.pinebark : mats.bark));

  // 덤불
  const bush = tree({ seed: 90, h: .5, r0: .03, levels: 2, kids: [6, 3], spread: 1.3, leafS: .55, cards: 2, col: ['#4c6426', '#7f8a36'], first: .1, ratio: .9, dens: 1, seg: 3 });
  { const l = []; const put = (x, z, s = 1) => { if (!inLot(x, z) || s < 0) l.push({ x, z, a: R() * 6.28, s: Math.abs(s) * (.8 + R() * .7) }); }; for (let i = 0; i < 260; i++) { const x = (R() - .5) * 150, z = (R() - .5) * 170, m = hillAmount(x, z); if (m > 0 && m < 14 && streamDist(x, z) > 6 && roadDist(x, z) > 4) put(x, z, 1.3); } for (const [x0, z0, x1, z1] of [[30, -4, 30, 14], [-32, -14, -32, 0], [-17, -50, -17, -29], [15.2, -50, 15.2, -30]]) for (let i = 0; i < 9; i++) put(lerp(x0, x1, R()) + (R() - .5), lerp(z0, z1, R()), -1.1); place(bush, mats.leaf, l); }

  // ---- 풀과 벼 ----
  const tuft = merged(k => { const r = rng(6); for (let i = 0; i < 7; i++) k.add('a', blade((r() - .5) * .30, (r() - .5) * .30, r() * 6.28, .13 + r() * .17, .04 + r() * .15, .0075 + r() * .005, 2), null, i % 3 ? '#76913c' : '#93924c'); });
  const riceG = merged(k => { const r = rng(9); for (let i = 0; i < 5; i++) k.add('a', blade((r() - .5) * .18, (r() - .5) * .18, r() * 6.28, .74 + r() * .24, .16 + r() * .22, .010, 2, .1), null, i % 2 ? '#a9a044' : '#8b9a40'); for (let i = 0; i < 5; i++) { const a = r() * 6.28, h = .74 + r() * .16, l = .16 + r() * .1, x = (r() - .5) * .16, z = (r() - .5) * .16, pts = []; for (let j = 0; j < 4; j++) { const t = j / 3; const p = V3(x + Math.cos(a) * l * t * 1.25, h + .10 * Math.sin(t * 2.4) - t * t * .15, z + Math.sin(a) * l * t * 1.25); p.side = { x: -Math.sin(a), z: Math.cos(a) }; pts.push(p); } k.add('a', strip(pts, .011, .017), null, i % 3 ? '#d9ae4c' : '#c79a3e'); } });
  const grass = carpet(scene, tx, tuft, { L: 46, count: 46000 });
  const rice = carpet(scene, tx, riceG, { L: 40, count: 22000, grid: true, rice: true });

  // 멀리서 보이는 벼 윗면
  const riceMat = patch(new T.MeshLambertMaterial({ side: T.DoubleSide }), {
    uniforms: { uNoise: { value: tx.noise }, uRice: { value: tx.rice } }, fPars: FNOISE + 'uniform sampler2D uRice;',
    vPars: 'uniform vec3 uCam;', vBegin: '{float d=distance(position.xz,uCam.xz);transformed.y-=(1.-smoothstep(5.,16.,d))*.26*step(.5,uv.y);}',
    fColor: `{vec2 w=vWp.xz;vec4 n=texture2D(uNoise,w*.045),g=texture2D(uNoise,w*.03-uTime*vec2(.045,.02));vec3 c=mix(texture2D(uRice,w*.42).rgb,texture2D(uRice,w.yx*.13).rgb,.35);
      c*=mix(vec3(.78,.95,.66),vec3(1.2,1.06,.84),smoothstep(.2,.75,n.r))*(1.+(g.r-.35)*.55*uWind);c*=.8+.2*smoothstep(-.4,.4,sin(w.x*22.4));if(vRc<.98)c*=mix(.25,.95,vRc);diffuseColor.rgb=c*1.12;}`,
    fNormal: `normal=normalize((viewMatrix*vec4(normalize(vec3(0.,1.,0.)+uL*.75),0.)).xyz);`, fLight: BACKLIT,
  });
  { const ob = riceMat.onBeforeCompile; riceMat.onBeforeCompile = s => { ob(s); s.vertexShader = s.vertexShader.replace('uniform vec3 uCam;', 'uniform vec3 uCam;varying float vRc;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvRc=uv.y;'); s.fragmentShader = s.fragmentShader.replace('uniform sampler2D uRice;', 'uniform sampler2D uRice;varying float vRc;'); }; }
  for (const f of FIELDS) if (f[4] === 'rice') {
    const [x0, z0, x1, z1] = f, y0 = H((x0 + x1) / 2, (z0 + z1) / 2), pos = [], uv = [], ix = [], nx = Math.round(x1 - x0), nz = Math.round(z1 - z0), i0 = .35, top = .74;
    const hh = (x, z) => y0 + top + (fbm(x * .7 + 50, z * .7 + 50, 2) - .5) * .14;
    for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const x = lerp(x0 + i0, x1 - i0, i / nx), z = lerp(z0 + i0, z1 - i0, j / nz); pos.push(x, hh(x, z), z); uv.push(0, 1); if (i && j) { const k = j * (nx + 1) + i; ix.push(k - nx - 2, k - 1, k, k - nx - 2, k, k - nx - 1); } }
    const side = (n, fn) => { for (let i = 0; i <= n; i++) { const [x, z] = fn(i / n), k = pos.length / 3; pos.push(x, hh(x, z), z, x, y0, z); uv.push(0, .97, 0, 0); if (i) ix.push(k - 2, k - 1, k, k - 1, k + 1, k); } };
    const X0 = x0 + i0, X1 = x1 - i0, Z0 = z0 + i0, Z1 = z1 - i0; side(nx, t => [lerp(X0, X1, t), Z0]); side(nx, t => [lerp(X0, X1, t), Z1]); side(nz, t => [X0, lerp(Z0, Z1, t)]); side(nz, t => [X1, lerp(Z0, Z1, t)]);
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(pos.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix);
    const m = new T.Mesh(g, riceMat); m.receiveShadow = true; scene.add(m);
  }

  // ---- 코스모스 길 ----
  const cosmos = patch(new T.MeshLambertMaterial({ map: tx.petal, side: T.DoubleSide, vertexColors: true, alphaTest: .4 }), { vPars: 'uniform float uTime,uWind;', vBegin: `{float a=instanceMatrix[3].x*.6+uTime*1.7;transformed.xz+=vec2(sin(a),cos(a*.83))*.07*position.y*position.y*uWind;}`, fNormal: LEAF_N('.7'), fLight: BACKLIT });
  const stem = patch(new T.MeshLambertMaterial({ side: T.DoubleSide, vertexColors: true }), { vPars: 'uniform float uTime,uWind;', vBegin: `{float a=instanceMatrix[3].x*.6+uTime*1.7;transformed.xz+=vec2(sin(a),cos(a*.83))*.07*position.y*position.y*uWind;}`, fNormal: LEAF_N('.7'), fLight: BACKLIT });
  const flowers = [], fl = new Kit(), stt = new Kit(); { const r = rng(14); for (let i = 0; i < 6; i++) { const a = r() * 6.28, h = .55 + r() * .5, o = .12 + r() * .2, x = Math.cos(a) * o, z = Math.sin(a) * o; { const g = stalk(a, h, o, .0065); stt.add('a', g, null, '#6f8a3a'); }; fl.add('a', new T.PlaneGeometry(.085, .085), M(x, h + .005, z, -1.2 + r() * .9, r() * 6.28, 0)); for (let j = 0; j < 5; j++) stt.add('a', blade(x * (j / 9), z * (j / 9), r() * 6.28, .1 + r() * .1, .16, .004, 2), M(0, h * j / 9, 0), '#6d8836'); } }
  const spots = []; for (let i = 0; i < 5200 && spots.length < 820; i++) { const k = R() * ROAD.length | 0, p = ROAD[k]; if (p.z < 38 || p.z > 98) continue; const s = R() < .5 ? -1 : 1, o = 2.15 + Math.pow(R(), 1.5) * 1.5, q = ROAD[Math.min(k + 1, ROAD.length - 1)], w = ROAD[Math.max(k - 1, 0)], l = Math.hypot(q.x - w.x, q.z - w.z); const x = p.x - (q.z - w.z) / l * o * s, z = p.z + (q.x - w.x) / l * o * s; if (fbm(x * .16 + 3, z * .16 + 30, 2) < .43 || maskAt(x, z)[1] > .1 || Math.hypot(x - 13, z - 71) < 5 || Math.hypot(x - 5.5, z - 80) < 2.5) continue; spots.push([x, z]); }
  for (let i = 0; i < 90; i++) { const x = lerp(1.5, 6, R()), z = lerp(-3, 8, R()); if (roadDist(x, z) > 2.3) spots.push([x, z]); }
  ['#f7f2f4', '#e58bb4', '#c23a78'].forEach((c, i) => { const l = spots.filter((_, j) => j % 3 === i), a = new T.InstancedMesh(fl.geo('a'), cosmos, l.length), b = new T.InstancedMesh(stt.geo('a'), stem, l.length), col = new T.Color(c); l.forEach(([x, z], j) => { const m = M(x, H(x, z) - .02, z, 0, R() * 6.28, 0, .75 + R() * .55); a.setMatrixAt(j, m); b.setMatrixAt(j, m); a.setColorAt(j, col); }); a.receiveShadow = b.receiveShadow = true; scene.add(a, b); });

  // ---- 억새 ----
  const pam = new Kit(), pst = new Kit(); { const r = rng(55); for (let i = 0; i < 26; i++) pst.add('a', blade((r() - .5) * .3, (r() - .5) * .3, r() * 6.28, .7 + r() * .7, .35 + r() * .5, .013, 4, .2), null, i % 3 ? '#8f9446' : '#b3a262'); for (let i = 0; i < 8; i++) { const a = r() * 6.28, h = 1.35 + r() * .5, o = .1 + r() * .35; pst.add('a', stalk(a, h, o, .0042), null, '#b8a670'); for (const q of [0, 1.57]) pam.add('a', new T.PlaneGeometry(.26, .42), M(Math.cos(a) * o, h + .14, Math.sin(a) * o, 0, a + q, 0), '#f3e9d2'); } }
  const plume = patch(new T.MeshLambertMaterial({ map: tx.plume, side: T.DoubleSide, vertexColors: true, alphaTest: .25, alphaToCoverage: true }), { vPars: 'uniform float uTime,uWind;', vBegin: `{float a=instanceMatrix[3].x*.4+uTime*1.3;transformed.xz+=vec2(sin(a),cos(a*.83))*.06*position.y*position.y*uWind;}`, fNormal: LEAF_N('.9'), fLight: BACKLIT });
  { const l = []; for (let i = 0; i < 4000 && l.length < 360; i++) { const p = STREAM[(.22 + R() * .56) * STREAM.length | 0], a = R() * 6.28, o = 3.6 + R() * 3.4, x = p.x + Math.cos(a) * o, z = p.z + Math.sin(a) * o, d = streamDist(x, z); if (d < 4.3 || d > 7 || roadDist(x, z) < 3.4 || Math.abs(x) > 78 || fbm(x * .1 + 8, z * .1 + 8, 2) < .45 || maskAt(x, z)[1] > .05 || (Math.abs(x + 9) < 3 && z < 31)) continue; l.push(M(x, H(x, z) - .05, z, 0, R() * 6.28, 0, .8 + R() * .5)); } for (const [k, m] of [[pam, plume], [pst, stem]]) { const q = new T.InstancedMesh(k.geo('a'), m, l.length); l.forEach((v, i) => q.setMatrixAt(i, v)); q.castShadow = false; q.receiveShadow = m !== plume; scene.add(q); } }

  // 냇가 돌
  { let g = new T.IcosahedronGeometry(1, 2); const P = g.attributes.position; for (let i = 0; i < P.count; i++) { const v = V3().fromBufferAttribute(P, i), k = .78 + fbm(v.x * 1.3 + 9, v.y * 1.3 + v.z * 1.7 + 9, 3) * .45; P.setXYZ(i, v.x * k, v.y * k * .7, v.z * k); } g = weld(g, .35); const l = []; for (let i = 0; i < 520; i++) { const p = STREAM[(.24 + R() * .52) * STREAM.length | 0], a = R() * 6.28, o = Math.pow(R(), .6) * 5, x = p.x + Math.cos(a) * o, z = p.z + Math.sin(a) * o; const s = .08 + Math.pow(R(), 4) * .65; l.push(M(x, H(x, z) + s * .15, z, R() * .6, R() * 6.28, 0, s * (1 + R() * .5), s, s)); }
    // 징검다리
    for (let i = 0; i < 9; i++) l.push(M(-9 + Math.sin(i * 2.1) * .12, WATER_Y - .02, 27.4 + i * .82, 0, i, 0, .46, .34, .4));
    const m = new T.InstancedMesh(g, mats.rock, l.length); l.forEach((v, i) => m.setMatrixAt(i, v)); m.castShadow = m.receiveShadow = true; scene.add(m); }
  return { grass, rice };
}
