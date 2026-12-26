// All sound is made live in the browser: no audio files.
const Snd = (() => {
  let ac, out, verb, wind, beatT = 0, on = true, whis;
  const rnd = (a, b) => a + Math.random() * (b - a);
  function init() {
    if (ac) { if (ac.state !== 'running') ac.resume(); return; }
    try { ac = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
    const comp = ac.createDynamicsCompressor(); comp.connect(ac.destination);
    out = ac.createGain(); out.gain.value = on ? .9 : 0; out.connect(comp);
    // big stone room echo
    const L = ac.sampleRate * 3.2, ir = ac.createBuffer(2, L, ac.sampleRate);
    for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < L; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / L, 3.2); }
    verb = ac.createConvolver(); verb.buffer = ir; const vg = ac.createGain(); vg.gain.value = .5; verb.connect(vg); vg.connect(out);
    // wind
    const w = noise(true), f = ac.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 320; f.Q.value = 1.6;
    wind = ac.createGain(); wind.gain.value = .09; w.connect(f); f.connect(wind); wind.connect(out);
    const lfo = ac.createOscillator(), lg = ac.createGain(); lfo.frequency.value = .07; lg.gain.value = 170; lfo.connect(lg); lg.connect(f.frequency); lfo.start();
    // drone
    for (const [fr, g] of [[41.2, .15], [41.7, .13], [61.9, .05], [87.6, .018]]) {
      const o = ac.createOscillator(), a = ac.createGain(), lp = ac.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = fr; lp.frequency.value = 130; a.gain.value = g; o.connect(lp); lp.connect(a); a.connect(out); o.start();
    }
    // whispers, silent until she is near
    const wn = noise(true), b1 = ac.createBiquadFilter(), am = ac.createGain(), al = ac.createOscillator(), ag = ac.createGain(); b1.type = 'bandpass'; b1.frequency.value = 2600; b1.Q.value = 2.4; am.gain.value = .5; al.type = 'square'; al.frequency.value = 5.3; ag.gain.value = .5; al.connect(ag); ag.connect(am.gain); al.start();
    whis = { g: ac.createGain(), p: ac.createStereoPanner ? ac.createStereoPanner() : ac.createGain() }; whis.g.gain.value = 0; wn.connect(b1); b1.connect(am); am.connect(whis.g); whis.g.connect(whis.p); whis.p.connect(out); whis.p.connect(verb);
    ambient();
  }
  function noise(loop) { const n = ac.createBuffer(1, ac.sampleRate * 3, ac.sampleRate), d = n.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const s = ac.createBufferSource(); s.buffer = n; s.loop = loop; s.start(); return s; }
  function tone(f, t, dur, g, type = 'sine', wet = 1, slide) {
    const o = ac.createOscillator(), a = ac.createGain(), at = ac.currentTime + t; o.type = type; o.frequency.setValueAtTime(f, at); if (slide) o.frequency.exponentialRampToValueAtTime(slide, at + dur);
    a.gain.setValueAtTime(0, at); a.gain.linearRampToValueAtTime(g, at + .008); a.gain.exponentialRampToValueAtTime(.0001, at + dur); o.connect(a); a.connect(out); if (wet) a.connect(verb); o.start(at); o.stop(at + dur + .05);
  }
  function burst(freq, dur, g, q = 3, t = 0, slide) {
    const n = noise(false), f = ac.createBiquadFilter(), a = ac.createGain(), at = ac.currentTime + t; f.type = 'bandpass'; f.Q.value = q; f.frequency.setValueAtTime(freq, at); if (slide) f.frequency.exponentialRampToValueAtTime(slide, at + dur);
    a.gain.setValueAtTime(0, at); a.gain.linearRampToValueAtTime(g, at + .01); a.gain.exponentialRampToValueAtTime(.0001, at + dur); n.connect(f); f.connect(a); a.connect(out); a.connect(verb); n.stop(at + dur + .1);
  }
  const S = {
    creak() { const b = rnd(70, 130), n = 9 + Math.random() * 14 | 0; for (let i = 0; i < n; i++) burst(b * 6 * (1 + i * .03), .05, .12, 14, i * rnd(.04, .08)); },
    knock() { for (let i = 0; i < 3; i++) { tone(75, i * .34, .22, .5, 'sine', 1, 42); burst(300, .06, .25, 2, i * .34); } },
    drip() { tone(rnd(900, 1500), 0, .12, .07, 'sine', 1, 500); },
    bell() { for (const [m, g] of [[1, .14], [2.4, .06], [3.9, .03]]) tone(196 * m, 0, 3.4, g); },
    box() { const sc = [440, 523.3, 587.3, 659.3, 698.5, 880, 830.6]; let t = 0; for (let i = 0; i < 6; i++) { const f = sc[Math.random() * sc.length | 0]; tone(f, t, 1.5, .035); tone(f * 3.01, t, .4, .008); t += rnd(.35, .8); } },
    tick() { burst(2400, .03, .12, 6); }, paper() { burst(3200, .22, .12, .7, 0, 1500); }, click() { burst(1800, .04, .25, 2); tone(120, 0, .06, .2, 'square', 0); },
    pour() { burst(700, .9, .22, 1.2, 0, 1700); }, wrong() { tone(98, 0, 1.2, .3, 'sawtooth', 1, 60); tone(104, 0, 1.2, .25, 'sawtooth', 1, 63); },
    right() { [220, 277.2, 329.6, 440].forEach((f, i) => tone(f, i * .13, 2.4, .11)); S.unlock(.6); }, unlock(t = 0) { burst(900, .08, .5, 2, t); tone(90, t + .05, .4, .4, 'sine', 1, 45); },
    sting() { for (const f of [233, 247, 262, 311, 330]) tone(f * 2, 0, 1.6, .06, 'sawtooth', 1, f * 1.8); tone(50, 0, 1.4, .6, 'sine', 1, 30); },
    scream() { for (const f of [610, 655, 740, 930, 1240, 1310]) tone(f, 0, 1.5, .16, 'sawtooth', 1, f * rnd(1.25, 1.6)); burst(2400, 1.3, .9, .6, 0, 900); tone(44, 0, 1.8, .9, 'sine', 1, 26); },
    beat(v) { tone(58, 0, .16, .55 * v, 'sine', 0, 38); tone(50, .19, .2, .4 * v, 'sine', 0, 34); }
  };
  function ambient() { const go = () => { if (ac && ac.state === 'running' && !document.hidden) S[['creak', 'creak', 'box', 'drip', 'knock', 'bell', 'drip', 'box'][Math.random() * 8 | 0]](); setTimeout(go, rnd(7000, 17000)); }; setTimeout(go, 5000); }
  document.addEventListener('visibilitychange', () => { if (ac) document.hidden ? ac.suspend() : ac.resume(); });
  return {
    init, play(n, ...a) { if (ac && on) try { S[n](...a); } catch (e) { } },
    near(v, pan) { if (!whis) return; whis.g.gain.setTargetAtTime(v * .5, ac.currentTime, .4); if (whis.p.pan) whis.p.pan.setTargetAtTime(Math.max(-1, Math.min(1, pan)), ac.currentTime, .1); },
    fear(f, dt) { beatT -= dt; if (f > .22 && beatT < 0) { beatT = 1.15 - f * .65; this.play('beat', f); } },
    set(v) { on = v; if (out) out.gain.value = v ? .9 : 0; }
  };
})();
