import * as T from 'three';
import { U, V3, lerp, clamp, smooth, patch } from './util.js';
import { makeTextures } from './textures.js';
import { H, maskAt, streamDist, hillAmount, roadDist, WATER_Y } from './world.js';
import { makeLand } from './land.js';
import { makePlants } from './plants.js';
import { buildVillage, makeMaterials } from './village.js';
import { makeLife } from './life.js';
import { Post } from './post.js';
import { makeAudio } from './audio.js';

const $ = id => document.getElementById(id), touch = matchMedia('(pointer:coarse)').matches, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const store = { get(k) { try { return localStorage.getItem('village3d.' + k); } catch { return null; } }, set(k, v) { try { localStorage.setItem('village3d.' + k, v); } catch { } } };
const wait = () => new Promise(r => { const t = setTimeout(r, 60); requestAnimationFrame(() => { clearTimeout(t); setTimeout(r, 0); }); });
const load = async (p, s) => { $('bar').style.width = p + '%'; $('state').textContent = s; await wait(); };

// 화질 단계: 픽셀 비율, AO, MSAA, 그림자, 풀, 벼
const TIERS = { low: [1, 0, 0, 1536, 9000, 5000, 30], mid: [1.4, 0, 4, 2048, 18000, 10000, 36], high: [1.75, 1, 4, 4096, 46000, 18000, 46] };
// 시간별 빛. 색은 sRGB, 뒤 숫자는 배율
const KEYS = [
  // 시각  하늘위        지평선        태양둘레      햇빛            하늘빛        땅빛       안개  노출  밤 빛내림
  [4.5, '#0f1d3c', .6, '#2c3c66', .65, '#1a2440', .3, '#a9c2f0', 1.15, '#5a74ac', 1.25, '#2c3648', 1, .0040, 1.25, 1, 0],
  [5.9, '#3c5688', .7, '#d99a86', .75, '#ff8a50', .8, '#ff9a62', .0, '#8a94b8', .8, '#4a4038', .6, .0095, 1.15, .45, .5],
  [7.2, '#4f82bd', .8, '#f0dcbc', 1.0, '#ffb870', .6, '#ffcf9a', 3.6, '#b4c8e2', 1.5, '#8a7a58', 1.1, .0052, 1.0, 0, 1],
  [10, '#2f6fb8', .8, '#bcd3e2', .85, '#fff0d0', .25, '#fff0d6', 4.3, '#b0ccee', 1.5, '#8a7c5c', 1.2, .0014, .92, 0, .35],
  [14, '#2b69b2', .8, '#b8d0e0', .85, '#fff0d0', .25, '#fff2dc', 4.4, '#b0ccee', 1.5, '#8a7c5c', 1.2, .0013, .92, 0, .3],
  [16.6, '#4a86c6', .9, '#efe0c0', 1.0, '#ffc27a', .42, '#ffd6a2', 4.7, '#b4c8e4', 1.55, '#94805a', 1.25, .0015, 1.0, 0, .7],
  [17.7, '#5078b0', .85, '#f5bd88', 1.05, '#ff9440', .8, '#ffac66', 4.4, '#b0b6d4', 1.5, '#927050', 1.25, .0024, 1.1, .04, 1.2],
  [18.7, '#33457c', .6, '#dc7a5c', .75, '#ff6a30', 1.0, '#ff7a40', .0, '#9a94be', 1.3, '#5a4846', .9, .0042, 1.25, .5, .7],
  [19.7, '#14234a', .6, '#3a4a78', .65, '#2a2a48', .3, '#a9c2f0', 1.15, '#5a74ac', 1.3, '#2c3648', 1, .0040, 1.25, 1, 0],
  [24, '#0e1a38', .6, '#283658', .6, '#141c34', .3, '#a9c2f0', 1.2, '#5470a8', 1.2, '#283042', 1, .0038, 1.3, 1, 0],
];

(async () => {
  const renderer = new T.WebGLRenderer({ canvas: $('view'), powerPreference: 'high-performance', antialias: false });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.info.autoReset = false;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(62, 1, .12, 2600);
  await load(8, '흙과 돌을 굽는 중'); const tx = makeTextures();
  U.uLC = { value: new T.Color() }; const mats = makeMaterials(tx);
  await load(30, '산과 개울을 놓는 중'); makeLand(scene, tx);
  await load(48, '집을 짓는 중'); try { await Promise.race([Promise.all(['700 80px "Gowun Batang"', '400 40px "Gowun Dodum"'].map(f => document.fonts.load(f, '달래마을회관 버스시간표읍내장터입구당막차를놓치지마세요'))), new Promise(r => setTimeout(r, 2500))]); } catch { }
  const vil = buildVillage(scene, tx, mats);
  await load(70, '벼와 나무를 심는 중'); const pl = makePlants(scene, tx, mats, vil.solids);
  await load(88, '동물들을 부르는 중'); const life = makeLife(scene, tx, mats, vil);

  // ---- 빛 ----
  const sun = new T.DirectionalLight(0xffffff, 3), hemi = new T.HemisphereLight(0xffffff, 0x888888, 1); sun.castShadow = true; scene.add(sun, sun.target, hemi);
  { const s = sun.shadow, c = s.camera; c.left = c.bottom = -62; c.right = c.top = 62; c.near = 10; c.far = 420; s.bias = -.0004; s.normalBias = .05; s.radius = 2.2; }
  const lamps = vil.lamps.map(p => { const l = new T.PointLight('#ffb866', 0, 17, 1.6); l.position.copy(p); scene.add(l); return l; });
  const porch = [[18.3, H(18, 4) + 2.3, 7.6], [-1, H(-1, -41) + 2.6, -41]].map(p => { const l = new T.PointLight('#ffa850', 0, 10, 1.7); l.position.set(...p); scene.add(l); return l; });

  const post = new Post(renderer), look = { th: 1.6, exposure: 1, rays: 1, rayCol: V3() }, sunPos = V3();
  let tier, shadowDirty = true, hour = 16.95, hourTo = hour; const lastS = V3(1e9, 0, 0);
  const resize = () => { const w = innerWidth, h = innerHeight, t = TIERS[tier], pr = Math.min(devicePixelRatio || 1, t[0]) * scaleQ; renderer.setPixelRatio(pr); renderer.setSize(w, h, false); cam.aspect = w / h; cam.fov = w < h ? 74 : 62; cam.updateProjectionMatrix(); post.samples = t[2]; post.ao = !!t[1]; post.size(Math.round(w * pr), Math.round(h * pr)); };
  let scaleQ = 1; const setTier = n => { tier = n; const t = TIERS[n]; if (sun.shadow.mapSize.x !== t[3]) { sun.shadow.mapSize.set(t[3], t[3]); sun.shadow.map?.dispose(); sun.shadow.map = null; } pl.grass.mesh.geometry.instanceCount = Math.min(t[4], pl.grass.max); pl.rice.mesh.geometry.instanceCount = Math.min(t[5], pl.rice.max); pl.grass.uLn.value = pl.rice.uLn.value = t[6]; pl.rice.uLn.value = Math.min(40, t[6]); shadowDirty = true; scaleQ = 1; resize(); document.querySelectorAll('[data-q]').forEach(b => b.setAttribute('aria-pressed', b.dataset.q === n)); };

  // ---- 시간 ----
  const ca = new T.Color(), cb = new T.Color();
  const setHour = h => {
    hour = h; let i = KEYS.findIndex(k => k[0] > h); i = i < 1 ? (i < 0 ? KEYS.length - 1 : 1) : i; const a = KEYS[i - 1], b = KEYS[i], t = clamp((h - a[0]) / (b[0] - a[0]));
    const col = (o, j) => o.copy(ca.set(a[j]).multiplyScalar(a[j + 1])).lerp(cb.set(b[j]).multiplyScalar(b[j + 1]), t), num = j => lerp(a[j], b[j], t);
    col(U.uZen.value, 1); col(U.uHor.value, 3); col(U.uGlow.value, 5); col(U.uLC.value, 7); const hs = col(ca.clone(), 9), hg = col(ca.clone(), 11);
    U.uFog.value = num(13); look.exposure = num(14); U.uNight.value = num(15); look.rays = num(16); look.th = lerp(1.7, .55, U.uNight.value);
    const an = (h - 6) / 12.6 * Math.PI, el = Math.sin(an) * .82; U.uSunDir.value.set(Math.cos(an), el, .42 + .25 * Math.sin(an)).normalize();
    const night = h < 5.9 || h > 18.7; night ? U.uL.value.set(-.42, .62, .5).normalize() : U.uL.value.copy(U.uSunDir.value); if (U.uL.value.y < .05) { U.uL.value.y = .05; U.uL.value.normalize(); }
    sun.color.copy(U.uLC.value); sun.intensity = 1; hemi.color.copy(hs); hemi.groundColor.copy(hg); hemi.intensity = 1.25; look.rayCol.set(U.uGlow.value.r, U.uGlow.value.g, U.uGlow.value.b).multiplyScalar(.5);
    const n = smooth(.3, .8, U.uNight.value); lamps.forEach(l => l.intensity = n * 34); porch.forEach(l => l.intensity = n * 11); shadowDirty = true;
    const hh = Math.floor(h) % 24, mm = Math.floor(h % 1 * 60); $('clock').textContent = `${hh < 12 ? '오전' : '오후'} ${hh % 12 || 12}:${String(mm).padStart(2, '0')}`; if (document.activeElement !== $('hour')) $('hour').value = h; $('hour').setAttribute('aria-valuetext', $('clock').textContent);
  };

  // ---- 플레이어 ----
  const p = V3(8.6, 0, 84), vel = V3(), key = {}, joy = { x: 0, y: 0 }; let yaw = .12, pitch = -.02, vy = 0, feet = H(p.x, p.z), ground = true, bob = 0, stepAt = 0, mode = 'intro', eye = feet + 1.62, surfK = 'hard';
  const inside = (b, x, z, pad) => { const dx = x - b.x, dz = z - b.z, c = Math.cos(b.a), s = Math.sin(b.a), u = dx * c - dz * s, v = dx * s + dz * c; return [Math.abs(u) - b.hx - pad, Math.abs(v) - b.hz - pad, u, v, c, s]; };
  const floorAt = (x, z, y) => { let h = H(x, z), k = null; for (const f of vil.floors) { if (Math.abs(f.x - x) > 8 || Math.abs(f.z - z) > 8 || f.y > y + .62 || f.y < h) continue; const q = inside(f, x, z, 0); if (q[0] < 0 && q[1] < 0) { h = f.y; k = f; } } return [h, k]; };
  const collide = () => { for (let it = 0; it < 2; it++) for (const b of vil.solids) { const dx = p.x - b.x, dz = p.z - b.z; if (b.r) { const R = b.r + .3, d = Math.hypot(dx, dz); if (d < R && d > 1e-4) { p.x += dx / d * (R - d); p.z += dz / d * (R - d); } } else { const m = b.hx + b.hz + 1; if (Math.abs(dx) > m || Math.abs(dz) > m) continue; const [a, c, u, v, cs, sn] = inside(b, p.x, p.z, .28); if (a < 0 && c < 0) { let U_ = 0, V_ = 0; a > c ? U_ = -a * Math.sign(u) : V_ = -c * Math.sign(v); p.x += U_ * cs + V_ * sn; p.z += -U_ * sn + V_ * cs; } } } };
  const walk = dt => {
    let fx = (key.KeyD || key.ArrowRight ? 1 : 0) - (key.KeyA || key.ArrowLeft ? 1 : 0) + joy.x, fz = (key.KeyS || key.ArrowDown ? 1 : 0) - (key.KeyW || key.ArrowUp ? 1 : 0) + joy.y; const l = Math.hypot(fx, fz); if (l > 1) { fx /= l; fz /= l; }
    const m = maskAt(p.x, p.z), inRice = m[1] > .7 && ground, wet = feet < WATER_Y - .05, sp = (key.ShiftLeft || key.ShiftRight || l > .97 && joy.run ? 6.2 : 3.1) * (inRice ? .6 : 1) * (wet ? .6 : 1), c = Math.cos(yaw), s = Math.sin(yaw), k = 1 - Math.exp(-dt * 11);
    vel.x += ((fx * c + fz * s) * sp - vel.x) * k; vel.z += ((-fx * s + fz * c) * sp - vel.z) * k; const ox = p.x, oz = p.z; p.x += vel.x * dt; p.z += vel.z * dt; collide();
    if (hillAmount(p.x, p.z) > 26 || p.z > 106 || Math.abs(p.x) > 104) { p.x = ox; p.z = oz; }
    const [g, fl] = floorAt(p.x, p.z, feet); if (key.Space && ground) { vy = 4.3; ground = false; } if (!ground || g < feet - .6) { vy -= 12 * dt; feet += vy * dt; ground = false; if (feet <= g) { feet = g; vy = 0; ground = true; } } else feet = g;
    const v = Math.hypot(p.x - ox, p.z - oz) / dt; if (ground && v > .4) { bob += dt * v * 2.05; if (bob > stepAt) { stepAt = bob + Math.PI; surfK = wet ? 'water' : fl ? (fl.y - H(p.x, p.z) > .45 ? 'wood' : 'hard') : roadDist(p.x, p.z) < 1.8 ? 'hard' : m[0] > .5 ? 'dirt' : 'grass'; audio.step(surfK); } }
    eye += (feet + 1.62 - eye) * (ground ? 1 - Math.exp(-dt * 13) : 1); const amp = calm ? 0 : Math.min(v / 3.1, 1.4) * .028;
    cam.position.set(p.x, eye + Math.sin(bob * 2) * amp, p.z); cam.rotation.set(pitch, yaw, 0, 'YXZ');
  };

  // ---- 조작 ----
  const audio = makeAudio(), view = $('view'); let drag = null, jid = null, jo = [0, 0], locked = false;
  const turn = (dx, dy, k) => { yaw -= dx * k; pitch = clamp(pitch - dy * k, -1.45, 1.45); };
  addEventListener('keydown', e => { if (mode !== 'walk' || e.target.tagName === 'INPUT' && e.code.startsWith('Arrow')) return; key[e.code] = 1; if (/Space|Arrow/.test(e.code) && e.target.tagName !== 'BUTTON') e.preventDefault(); });
  addEventListener('keyup', e => { key[e.code] = 0; }); addEventListener('blur', () => { for (const k in key) key[k] = 0; });
  const lock = () => { try { const r = view.requestPointerLock?.(); r?.catch?.(() => { }); } catch { } };
  document.addEventListener('pointerlockchange', () => { locked = document.pointerLockElement === view; document.body.classList.toggle('lock', locked); });
  addEventListener('mousemove', e => { if (locked && Math.abs(e.movementX) < 300) turn(e.movementX, e.movementY, .0021); });
  view.addEventListener('pointerdown', e => { if (mode !== 'walk') return; document.activeElement?.blur?.(); if (e.pointerType === 'mouse') { if (!locked) { drag = [e.pointerId, e.clientX, e.clientY]; lock(); } return; } try { view.setPointerCapture(e.pointerId); } catch { } if (e.clientX < innerWidth * .45 && jid === null) { jid = e.pointerId; jo = [e.clientX, e.clientY]; $('joy').style.cssText = `left:${e.clientX}px;top:${e.clientY}px;opacity:1`; } else drag = [e.pointerId, e.clientX, e.clientY]; });
  view.addEventListener('pointermove', e => { if (e.pointerId === jid) { let x = (e.clientX - jo[0]) / 52, y = (e.clientY - jo[1]) / 52; const l = Math.hypot(x, y); joy.run = l > 1.5; if (l > 1) { x /= l; y /= l; } joy.x = x; joy.y = y; $('knob').style.transform = `translate(${x * 36}px,${y * 36}px)`; } else if (drag?.[0] === e.pointerId && !locked) { turn(e.clientX - drag[1], e.clientY - drag[2], .0045); drag[1] = e.clientX; drag[2] = e.clientY; } });
  const up = e => { if (e.pointerId === jid) { jid = null; joy.x = joy.y = 0; $('joy').style.opacity = 0; $('knob').style.transform = ''; } if (drag?.[0] === e.pointerId) drag = null; }; addEventListener('pointerup', up); addEventListener('pointercancel', up);
  $('go').onclick = () => { mode = 'walk'; document.body.className = 'play'; audio.set(store.get('sound') !== '0'); snd(); if (!touch) lock(); setTimeout(() => document.body.classList.add('quiet'), 9000); $('go').blur(); };
  const snd = () => { $('sound').setAttribute('aria-pressed', audio.on); $('sound').textContent = audio.on ? '소리 켜짐' : '소리 꺼짐'; }; $('sound').onclick = () => { audio.set(!audio.on); store.set('sound', audio.on ? 1 : 0); snd(); };
  $('hour').oninput = e => { hourTo = +e.target.value; setHour(hourTo); }; $('hour').onchange = () => $('hour').blur(); document.querySelectorAll('[data-h]').forEach(b => b.onclick = () => { hourTo = +b.dataset.h; b.blur(); });
  let manual = store.get('q'); document.querySelectorAll('[data-q]').forEach(b => b.onclick = () => { manual = b.dataset.q; store.set('q', manual); setTier(manual); b.blur(); });
  $('menu').onclick = () => { const o = $('panel').toggleAttribute('data-open'); $('menu').setAttribute('aria-expanded', o); };

  // ---- 장소 이름 ----
  const PLACES = [['마을 입구 정류장', 11, 72, 9], ['황금 들녘', -14, 62, 16], ['개울 다리', 1, 30, 7], ['느티나무 정자', -15, 16, 8], ['파란 지붕 집', 17, 7, 10], ['주황 지붕 집', -17, -3, 11], ['달래마을회관', 19, -16, 9], ['비닐하우스', 49, -14, 13], ['기와집 달래당', -1, -38, 13]]; let place = '', pt = 0;
  const where = () => { const q = PLACES.find(q => Math.hypot(p.x - q[1], p.z - q[2]) < q[3]); if (q && q[0] !== place) { place = q[0]; $('place').textContent = place; $('place').classList.add('on'); clearTimeout(pt); pt = setTimeout(() => $('place').classList.remove('on'), 2600); } };

  // ---- 시작 화면의 카메라 ----
  const SHOTS = [[V3(-1.5, 2.6, 61), V3(3.2, 2.9, 53), V3(-3, 3.6, 0), V3(-3, 3.8, -8)], [V3(-27, 2.7, 24), V3(-23, 2.5, 25), V3(-10, 4, 14), V3(-4, 4, 6)], [V3(4, 6.6, -18), V3(-4, 6.2, -20), V3(-1, 5.4, -42), V3(-1, 5.2, -42)]]; const lk = V3();
  const intro = t => { const n = calm ? 0 : Math.floor(t / 14) % SHOTS.length, a = calm ? .5 : t / 14 % 1, s = SHOTS[n]; cam.position.lerpVectors(s[0], s[1], a); cam.position.y = Math.max(cam.position.y, H(cam.position.x, cam.position.z) + .6); cam.lookAt(lk.lerpVectors(s[2], s[3], a)); $('fade').style.opacity = calm ? 0 : Math.max(0, 1 - a * 14, a * 14 - 13); };

  const fwd = V3(), LB = new T.Matrix4(), Li = new T.Matrix4(), Z = V3(), Y = V3(0, 1, 0);
  const draw = (t, dt) => {
    U.uTime.value = t; U.uWind.value = (calm ? .35 : 1) * (.75 + .35 * Math.sin(t * .13)); U.uCam.value.copy(cam.position); cam.getWorldDirection(fwd); const L = pl.grass.uLn.value; const fl = Math.hypot(fwd.x, fwd.z) || 1; U.uC.value.set(cam.position.x + fwd.x / fl * L * .3, cam.position.z + fwd.z / fl * L * .3); life(t, dt, cam.position);
    const cx = cam.position.x + fwd.x * 26, cz = cam.position.z + fwd.z * 26; if (Math.hypot(cx - lastS.x, cz - lastS.z) > 5) shadowDirty = true;
    if (shadowDirty) { // 그림자 떨림을 막기 위해 텍셀 단위로 맞춘다
      lastS.set(cx, 0, cz); LB.lookAt(U.uL.value, Z, Y); Li.copy(LB).invert(); const s = 124 / sun.shadow.mapSize.x, c = V3(cx, 2, cz).applyMatrix4(Li); c.x = Math.round(c.x / s) * s; c.y = Math.round(c.y / s) * s; c.applyMatrix4(LB); sun.target.position.copy(c); sun.position.copy(c).addScaledVector(U.uL.value, 210); sun.target.updateMatrixWorld(); renderer.shadowMap.needsUpdate = true; shadowDirty = false;
    }
    sunPos.copy(cam.position).addScaledVector(U.uSunDir.value, 1000); renderer.info.reset(); post.render(scene, cam, sunPos, look);
  };

  setTier(manual in TIERS ? manual : touch ? (Math.min(screen.width, screen.height) > 700 ? 'mid' : 'low') : 'high'); setHour(hour);
  await load(96, '빛을 켜는 중'); addEventListener('resize', resize);
  let last = performance.now(), T0 = 0, slow = 0, n = 0, acc = 0; intro(0); draw(0, .016); await load(100, ''); document.body.className = 'ready';
  const loop = now => {
    if (!hook.pause) {
      const raw = (now - last) / 1000, dt = Math.min(raw, .05); last = now; T0 += dt; if (Math.abs(hourTo - hour) > .004) setHour(Math.abs(hourTo - hour) < .03 ? hourTo : hour + (hourTo - hour) * (1 - Math.exp(-dt * 2.2)));
      if (mode === 'walk') { walk(dt); where(); } else intro(T0); if ((n & 7) === 0) audio.tick(dt * 8, { water: streamDist(cam.position.x, cam.position.z), day: 1 - U.uNight.value, wind: U.uWind.value, tree: smooth(16, 5, Math.hypot(cam.position.x + 11.5, cam.position.z - 15.5)) });
      draw(T0, dt); n++;
      // 느리면 해상도 → 화질 순으로 스스로 낮춘다
      if (raw < .5) { acc += raw; slow++; } if (acc > 2.5) { const fps = slow / acc; acc = slow = 0; if (fps < 32 && !document.hidden) { if (!manual && tier !== 'low') setTier(tier === 'high' ? 'mid' : 'low'); else if (scaleQ > .6) { scaleQ *= .85; resize(); } } }
    } requestAnimationFrame(loop);
  };
  // 개발용: 원하는 자리에서 한 장 찍기
  const hook = window.VILLAGE = { pause: false, post, renderer, scene, cam, H, p, setTier, shot(x, y, z, yw, pt, h, t = 20) { this.pause = true; if (h != null) { hourTo = h; setHour(h); } cam.position.set(x, H(x, z) + y, z); cam.rotation.set(pt, yw, 0, 'YXZ'); cam.updateMatrixWorld(); shadowDirty = true; for (let i = 0; i < 2; i++) draw(t, .016); return { calls: renderer.info.render.calls, tris: renderer.info.render.triangles }; }, yaw(v) { yaw = v; }, step(dt) { walk(dt); return [p.x, feet, p.z]; }, key };
  requestAnimationFrame(loop);
})().catch(e => { console.error(e); $('state').textContent = '이 브라우저에서는 3D 화면(WebGL2)을 열 수 없어요. 최신 크롬, 엣지, 사파리에서 다시 열어 주세요.'; document.body.classList.add('err'); });
