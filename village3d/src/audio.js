// 소리도 전부 합성: 바람, 개울, 풀벌레, 매미, 새, 발소리
export function makeAudio() {
  let A, on = false, master, g = {}, tBird = 3, tCr = 0;
  const noise = (s, pink) => { const b = A.createBuffer(1, A.sampleRate * s, A.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = pink ? l * .97 + w * .03 : w; d[i] = pink ? l * 6 : w; } return b; };
  const loop = (buf, type, f, q, out) => { const s = A.createBufferSource(); s.buffer = buf; s.loop = true; const fl = A.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const v = A.createGain(); v.gain.value = 0; s.connect(fl).connect(v).connect(out); s.start(0, Math.random() * 2); return { v: v.gain, f: fl.frequency }; };
  const start = () => {
    A = new (window.AudioContext || window.webkitAudioContext)(); master = A.createGain(); master.gain.value = 0; master.connect(A.destination); const w = noise(5), p = noise(6, true);
    g.wind = loop(p, 'lowpass', 420, .6, master); g.leaf = loop(w, 'bandpass', 3400, .5, master); g.water = loop(w, 'bandpass', 900, .7, master); g.water2 = loop(w, 'bandpass', 2300, 1.6, master);
    g.bug = A.createGain(); g.bug.gain.value = 0; g.bug.connect(master); // 풀벌레: 빠르게 떨리는 고음
    for (const [f, r] of [[4350, 31], [4720, 26], [5230, 37]]) { const o = A.createOscillator(), m = A.createGain(), l = A.createOscillator(), lg = A.createGain(), s = A.createOscillator(), sg = A.createGain(), z = A.createGain(); o.frequency.value = f; l.frequency.value = r; lg.gain.value = .5; m.gain.value = .5; l.connect(lg).connect(m.gain); s.frequency.value = .35 + Math.random() * .5; sg.gain.value = .5; z.gain.value = .5; s.connect(sg).connect(z.gain); o.connect(m).connect(z).connect(g.bug);[o, l, s].forEach(q => q.start()); }
  };
  const chirp = () => { const t = A.currentTime, n = 2 + Math.random() * 4 | 0, f = 2600 + Math.random() * 1800, pn = A.createStereoPanner(); pn.pan.value = Math.random() * 1.6 - .8; pn.connect(master); for (let i = 0; i < n; i++) { const o = A.createOscillator(), v = A.createGain(), a = t + i * .13; o.frequency.setValueAtTime(f, a); o.frequency.exponentialRampToValueAtTime(f * (Math.random() < .5 ? 1.35 : .72), a + .08); v.gain.setValueAtTime(0, a); v.gain.linearRampToValueAtTime(.035, a + .015); v.gain.exponentialRampToValueAtTime(.0004, a + .1); o.connect(v).connect(pn); o.start(a); o.stop(a + .12); } };
  let stepBuf;
  return {
    get on() { return on; },
    set(v) { try { if (v && !A) start(); on = v; if (A) { A.resume(); master.gain.setTargetAtTime(v ? .8 : 0, A.currentTime, .4); } } catch { on = false; } },
    step(kind) { if (!on || !A) return; stepBuf ??= noise(.3); const s = A.createBufferSource(), f = A.createBiquadFilter(), v = A.createGain(), t = A.currentTime; s.buffer = stepBuf; s.playbackRate.value = .8 + Math.random() * .4; f.type = 'bandpass'; f.frequency.value = { grass: 2600, dirt: 900, hard: 480, wood: 240, water: 1500 }[kind]; f.Q.value = kind === 'wood' ? 3 : .8; v.gain.setValueAtTime({ grass: .10, dirt: .15, hard: .2, wood: .5, water: .32 }[kind], t); v.gain.exponentialRampToValueAtTime(.001, t + (kind === 'water' ? .28 : .13)); s.connect(f).connect(v).connect(master); s.start(t, Math.random() * .05); s.stop(t + .3); },
    tick(dt, { water, day, wind, tree }) {
      if (!on || !A) return; const t = A.currentTime, set = (p, v) => p.setTargetAtTime(v, t, .25); set(g.wind.v, .16 * wind); set(g.leaf.v, (.006 + tree * .03) * wind); const w = Math.pow(Math.max(0, 1 - water / 34), 2.4); set(g.water.v, w * .07); set(g.water2.v, w * .035); set(g.bug.gain, .003 + (1 - day) * .016);
      if ((tBird -= dt) < 0) { tBird = 2 + Math.random() * 7; if (day > .4) chirp(); }
    },
  };
}
