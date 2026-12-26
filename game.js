// Engine: each room is a path-traced 360° photograph in three light layers (torch, fire, moon).
// The shader mixes the layers live, so the torch, candle flicker, lightning and the ghost are all real light.
const $ = s => document.querySelector(s), TAU = Math.PI * 2, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, t) => a + (b - a) * t;
const store = { get() { try { return JSON.parse(localStorage.getItem('sixth-guest')) || {}; } catch (e) { return {}; } }, set(v) { try { localStorage.setItem('sixth-guest', JSON.stringify(v)); } catch (e) { } } };
const save = Object.assign({ open: 1, pts: {}, secrets: [], best: 0, sound: true, scares: true, sens: 1, name: '' }, store.get());
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- WebGL ---------- */
const cv = $('#gl'), gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
const VS = `#version 300 es
in vec2 p; out vec2 q; void main(){ q=p; gl_Position=vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float; in vec2 q; out vec4 o;
uniform sampler2D F,W,M,G; uniform mat3 R; uniform vec2 T; uniform float lod,time,torch,uv,fire,moon,fear,ghost,boost,seed; uniform vec3 aim,sc,gs; uniform vec4 gr;
vec3 dec(vec3 c){ c=min(pow(c,vec3(2.2)),vec3(.985)); return c/(1.-c); } // light is stored compressed, so flames stay brighter than white
float h(vec2 p){ vec3 a=fract(vec3(p.xyx)*.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
void main(){
  vec2 s=q; s*=1.+fear*.035*dot(s,s); vec3 d=normalize(R*vec3(s*T,1.));
  vec2 u=vec2(.5+atan(d.x,d.y)/6.2831853,.5-asin(clamp(d.z,-1.,1.))/3.14159265);
  float sh=fear*.0009; vec3 f,fl;
  f=vec3(textureLod(F,u+vec2(sh,0.),lod).r,textureLod(F,u,lod).g,textureLod(F,u-vec2(sh,0.),lod).b);
  vec3 w=dec(textureLod(W,u,max(0.,lod-1.)).rgb), m=dec(textureLod(M,u,max(0.,lod-1.)).rgb);
  // fine detail comes from the sharp torch layer
  fl=dec(textureLod(F,u,lod+1.7).rgb); f=dec(f); vec3 k=clamp((f+.004)/(fl+.004),.55,1.7); w*=mix(vec3(1.),k,.75); m*=mix(vec3(1.),k,.75);
  w*=sc.y; m*=sc.z; f*=sc.x;
  if(ghost>0.){ vec2 g=(u-gr.xy)/(gr.zw-gr.xy);
    if(g.x>0.&&g.x<1.&&g.y>0.&&g.y<1.){ vec2 e=min(g,1.-g)*vec2(1.,1.); float a=smoothstep(0.,.07,e.x)*smoothstep(0.,.03,g.y)*smoothstep(0.,.03,1.-g.y)*ghost; g.y=clamp(g.y,.003,.997)/3.;
      f=mix(f,dec(textureLod(G,g,0.).rgb)*gs.x,a); w=mix(w,dec(textureLod(G,g+vec2(0.,1./3.),0.).rgb)*gs.y,a); m=mix(m,dec(textureLod(G,g+vec2(0.,2./3.),0.).rgb)*gs.z,a); } }
  float c=dot(d,aim), b=smoothstep(.80,.985,c)*.55+smoothstep(.93,.995,c)*.75; b*=.93+.07*sin(acos(clamp(c,-1.,1.))*52.);
  float amb=.018+boost*.5;
  vec3 col=w*fire*(1.+boost)+m*moon+f*(torch*b*vec3(1.,.93,.80)*1.9+amb*vec3(1.,.92,.8));
  float lum=dot(f,vec3(.3,.5,.2)); col+=uv*(lum*vec3(.24,.07,.85)*b*1.5+b*vec3(.006,.001,.022));
  col+=torch*b*vec3(.0035,.0031,.0026);
  col*=1.85; col=(col*(2.51*col+.03))/(col*(2.43*col+.59)+.14); col=pow(clamp(col,0.,1.),vec3(1./2.2));
  float v=dot(q*vec2(.72,.78),q*vec2(.72,.78)); col*=1.-v*(.42+fear*.5); col=mix(col,vec3(dot(col,vec3(.33)))*vec3(1.1,.75,.72),fear*.45);
  col+=(h(gl_FragCoord.xy+seed)-.5)*(.035+fear*.05); o=vec4(col,1.);
}`;
const VQ = `#version 300 es
in vec2 p; uniform mat3 R; uniform vec2 T; uniform vec3 C,X; uniform vec2 S; out vec2 t; out vec3 w;
void main(){ t=p*.5+.5; w=C+X*p.x*S.x+vec3(0.,0.,1.)*p.y*S.y; vec3 v=w*R; gl_Position=vec4(v.x/T.x,v.y/T.y,0.,v.z); }`;
const FQ = `#version 300 es
precision highp float; in vec2 t; in vec3 w; uniform sampler2D D; uniform vec3 aim; uniform float uv,time; out vec4 o;
void main(){ float c=dot(normalize(w),aim); float b=smoothstep(.80,.985,c); float a=texture(D,vec2(t.x,1.-t.y)).a; o=vec4(vec3(.62,.42,1.)*a*b*uv*(.88+.12*sin(time*7.)),1.); }`;
const VP = `#version 300 es
in vec3 p; uniform mat3 R; uniform vec2 T; uniform vec3 aim; uniform float time,px,torch; out float a;
void main(){ vec3 w=p; w.z+=sin(time*.13+p.x*9.)*.12; w.x+=sin(time*.1+p.y*7.)*.12; vec3 v=w*R; gl_Position=vec4(v.x/T.x,v.y/T.y,0.,v.z); float c=dot(normalize(w),aim); a=(smoothstep(.86,.99,c)*torch*.5+.03)*step(.2,v.z); gl_PointSize=px*(.4+fract(p.x*97.)*.9)/max(.3,v.z); }`;
const FP = `#version 300 es
precision mediump float; in float a; out vec4 o; void main(){ float d=length(gl_PointCoord-.5)*2.; o=vec4(vec3(1.,.93,.8)*a*max(0.,1.-d)*.5,1.); }`;
let P1, PQ, PP, quad, dust, aniso;
function prog(v, f) { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); gl.attachShader(p, x); } gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } return { p, u }; }
function glInit() {
  P1 = prog(VS, FS); PQ = prog(VQ, FQ); PP = prog(VP, FP);
  quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  dust = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, dust); const a = []; for (let i = 0; i < 260; i++) { const r = .6 + Math.random() * 2.2, t = Math.random() * TAU; a.push(r * Math.cos(t), r * Math.sin(t), (Math.random() - .5) * 1.8); } gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(a), gl.STATIC_DRAW); gl.enableVertexAttribArray(0);
}
function tex(img, mip) {
  const max = gl.getParameter(gl.MAX_TEXTURE_SIZE); if (img.width > max) { const c = document.createElement('canvas'); c.width = max; c.height = max * img.height / img.width; c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); img = c; }
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); if (mip) gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, mip ? gl.REPEAT : gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); t.w = img.width; return t;
}
const imgs = {};
function image(n) { return imgs[n] || (imgs[n] = new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { delete imgs[n]; no(new Error('Could not load ' + n)); }; i.src = `a/${n}.jpg`; })); }
function writing(m) { // violet-lamp writing, drawn with drips
  const L = m.t.split('\n'), c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true }), fs = 120; c.width = 1024; c.height = 40 + L.length * fs * 1.12 + 90; x.textAlign = 'center'; x.fillStyle = '#fff'; x.shadowColor = '#fff'; x.shadowBlur = 16;
  let f = fs; x.font = `${f}px "Nothing You Could Do",cursive`; while (Math.max(...L.map(t => x.measureText(t).width)) > 960) x.font = `${f -= 4}px "Nothing You Could Do",cursive`;
  L.forEach((t, i) => { const y = 110 + i * f * 1.25; x.save(); x.translate(512, y); x.rotate((i % 2 ? 1 : -1) * .012); x.fillText(t, 0, 0); x.restore(); const w = x.measureText(t).width; for (let k = 0; k < 7; k++) { const X = 512 - w / 2 + Math.random() * w, l = 20 + Math.random() * 70; if (x.getImageData(X | 0, y - 12, 1, 1).data[3] > 120) { x.fillRect(X, y - 12, 2.5, l); x.beginPath(); x.arc(X + 1.2, y - 12 + l, 3.2, 0, 7); x.fill(); } } });
  m.tex = tex(c, false); m.h = m.w * c.height / c.width;
}

/* ---------- state ---------- */
const S = { mode: 'title', yaw: 0, pitch: 0, ty: 0, tp: 0, zoom: 1, tz: 1, torch: 1, uv: false, on: true, fear: 0, boost: 0, t: 0, aim: [0, 1, 0], ax: 0, ay: 0, mx: 0, my: 0, flick: 1, bolt: 0, boltT: 9, lit: 0 };
let room = null, deal = null, scene = null, spots = [], ghost = null, stat = null, T = [1, 1], R = null, busy = false;
const dirOf = p => { const x = p[0], y = p[1], z = p[2] - 1.6, l = Math.hypot(x, y, z); return [x / l, y / l, z / l]; }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const G = {
  save, store: () => store.set(save), clues: [], boost: 0,
  has: k => G.clues.some(c => c.k === k),
  clue(k, t) { if (G.has(k)) return; G.clues.push({ k, t }); const i = $('#bookb i'); i.hidden = false; i.textContent = G.clues.length; Snd.play('paper'); },
  say(t, ms) { const s = $('#say'); s.textContent = t; s.style.opacity = 1; clearTimeout(G.st); G.st = setTimeout(() => s.style.opacity = 0, ms || 2600 + t.length * 55); },
  fearUp(v) { S.fear = clamp(S.fear + v); },
  panel({ img, title, html, on, cls }) {
    const c = $('#card'); c.className = (img ? 'pic ' : '') + (/id="ok"|class="fuse"|data-o=/.test(html) ? 'pz' : ''); c.innerHTML = `<button class="x" aria-label="Close">×</button>${img ? `<div class="im" style="background-image:url(a/${img}.jpg)"></div>` : ''}<div class="tx"><h2>${title}</h2>${html}</div>`;
    $('#panel').hidden = false; c.scrollTop = 0; c.querySelector('.x').onclick = G.close; if (on) on(c); G.back = document.activeElement; if (matchMedia('(pointer:fine)').matches) (c.querySelector('.x')).focus({ preventScroll: true });
  },
  close() { $('#panel').hidden = true; S.tz = 1; if (S.mode === 'play') cv.focus?.(); if (G.onclose) { const f = G.onclose; G.onclose = null; f(); } },
  secret(i) { if (!save.secrets.includes(i)) { save.secrets.push(i); G.store(); } Snd.play('bell'); G.panel({ title: `Whisper ${i + 1} of 5`, html: `<p style="font-size:23px;line-height:1.4">${SECRETS[i]}</p><p class="dim">You have found ${save.secrets.length} of 5 whispers.${save.secrets.length === 5 ? ' You can hear all of her now. The ending will be different.' : ''}</p>` }); },
  wrong(t) { stat.wrong++; Snd.play('wrong'); buzz([60, 40, 120]); G.close(); G.fearUp(.22); S.lit = -1.2; G.say(t); if (!ghost?.on) summon(true); },
  solved(t) { if (busy) return; busy = true; G.close(); Snd.play('right'); dismiss(); S.fear = 0; G.say(t, 4500); S.lit = .3; setTimeout(() => finish(t), 3200); },
  finale() { G.close(); busy = true; dismiss(); finale(); }
};
const buzz = p => { try { navigator.vibrate && navigator.vibrate(p); } catch (e) { } };

/* ---------- ghost ---------- */
function dismiss() { if (ghost) ghost.on = 0, ghost.a = 0; }
function summon(force) {
  if (!room || ghost.on) return; const near = S.fear > .45 || (force && S.fear > .3), i = near ? 1 : 0, d = dirOf(room.gp[i]);
  if (!force && dot(d, S.fw) > .55) { ghost.wait = 2.5; return; } // she only appears where you are not looking
  ghost.on = 1; ghost.i = i; ghost.d = d; ghost.a = 0; ghost.age = 0; ghost.dark = 0; ghost.seen = 0; ghost.look = 0; S.lit = -.5; Snd.play('creak');
}
function ghostStep(dt) {
  if (!ghost) return; if (!ghost.on) { Snd.near(0, 0); ghost.a = Math.max(0, ghost.a - dt * 5); S.fear = Math.max(0, S.fear - dt * .018); if ((ghost.wait -= dt) < 0) { ghost.wait = 1; summon(false); } return; }
  ghost.age += dt; ghost.a = Math.min(1, ghost.a + dt * 3); const c = dot(ghost.d, S.fw), look = c > .9, light = S.on && dot(ghost.d, S.aim) > .94;
  const rt = dot(ghost.d, S.rt); Snd.near(.35 + S.fear * .7, rt);
  if (c > .72 && !ghost.seen) { ghost.seen = 1; Snd.play('sting'); buzz(90); if (!save.met) { save.met = 1; G.store(); G.say('Do not shine your light on her. Turn it off, or look away.', 5200); } }
  if (light && ghost.look > .35) S.fear += dt * (ghost.i ? .24 : .17); else if (look) S.fear += dt * .035; else S.fear += dt * .012; if (look) ghost.look += dt;
  if (!S.on || c < .1) ghost.dark += dt; else ghost.dark = Math.max(0, ghost.dark - dt * .5);
  if (ghost.dark > (ghost.seen ? 2.6 : 9)) { ghost.on = 0; ghost.wait = 24 + Math.random() * 30 - Math.min(14, room.i * 3); S.lit = -.25; S.fear *= .7; if (ghost.seen) G.say(S.on ? 'She is gone.' : 'She is gone. You can put the light back on.'); }
  if (S.fear >= 1) caught();
}
async function scareShow() {
  if (!save.scares) { Snd.play('bell'); return new Promise(r => setTimeout(r, 700)); }
  const c = $('#fx'), x = c.getContext('2d'); c.width = innerWidth; c.height = innerHeight; c.hidden = false; const fr = await Promise.all([0, 1, 2, 3, 4, 5, 6, 7].map(i => image('j' + i))); Snd.play('scream'); buzz([400]);
  const t0 = performance.now(); return new Promise(done => { (function f() { const t = (performance.now() - t0) / 1000, k = Math.min(7, t < .34 ? t * 13 : 4.4 + (t - .34) * 9) | 0, z = 1 + (t > .6 ? (t - .6) * .5 : 0), s = Math.max(c.width, c.height) / 900 * z * 1.04, j = calm ? 0 : 14; x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); x.drawImage(fr[k], c.width / 2 - 450 * s + (Math.random() - .5) * j, c.height / 2 - 450 * s + (Math.random() - .5) * j, 900 * s, 900 * s); if (t < 1.25) requestAnimationFrame(f); else { c.hidden = true; done(); } })(); });
}
async function caught() {
  if (busy) return; busy = true; stat.deaths++; $('#panel').hidden = true; await scareShow(); dismiss(); S.fear = 0; S.yaw = S.ty = 0; S.on = true; tools(); ghost.wait = 30;
  fade(`<h2>She found you</h2><p>${stat.deaths > 1 ? 'Again you wake on the cold floor.' : 'You wake on the cold floor.'} Your notes are still in your pocket. When she comes, turn off your torch and wait.</p><button class="btn go">Get up</button>`, () => { busy = false; fade(null); });
}

/* ---------- flow ---------- */
function fade(html, go) { const f = $('#fade'), d = f.firstElementChild; if (html === null) { f.classList.remove('on'); return; } d.innerHTML = html; f.classList.add('on'); const b = d.querySelector('.btn'); if (b) b.onclick = go; }
const wait = ms => new Promise(r => setTimeout(r, ms));
async function start(i) {
  Snd.init(); if (!gl) return; busy = true; const C = CASES[i]; S.mode = 'load'; $('#panel').hidden = true;
  fade(`<p class="dim">Case ${i + 1} of 5</p><h2>${C.name}</h2><p>${C.intro}</p><div id="bar"><i></i></div>`); await wait(calm ? 0 : 500); $('#title').hidden = true;
  try {
    const n = C.id, need = [n + '_flash', n + '_warm', n + '_moon', n + '_g1', n + '_g2', ...(i ? [] : Array.from({ length: 8 }, (_, k) => 'j' + k))]; let k = 0; const bar = () => { const b = $('#bar i'); if (b) b.style.width = ++k / need.length * 100 + '%'; };
    const im = await Promise.all(need.map(q => image(q).then(x => (bar(), x)))); await Promise.race([document.fonts.load('100px "Nothing You Could Do"'), wait(2500)]).catch(() => { });
    if (room) { for (const t of room.tex) gl.deleteTexture(t); scene.marks.forEach(m => gl.deleteTexture(m.tex)); }
    const inf = ROOM[n]; room = { i, id: n, tex: im.slice(0, 5).map((x, j) => tex(x, j < 3)), inf, gp: inf.gp }; need.slice(0, 5).forEach(q => delete imgs[q]);
  } catch (e) { fade(`<h2>The house did not load</h2><p>${esc(e.message)}. Check your connection and try again.</p><button class="btn go">Try again</button>`, () => start(i)); return; }
  deal = DEAL[C.id](); G.clues = []; G.boost = 0; S.boost = 0; stat = { t: 0, wrong: 0, hints: 0, deaths: 0 }; ghost = { on: 0, a: 0, wait: i ? 32 : 55, d: [0, 1, 0], i: 0 }; scene = SCENE[C.id](G, deal); scene.marks.forEach(writing);
  Object.assign(S, { yaw: 0, ty: 0, pitch: 0, tp: 0, fear: 0, on: true, uv: false, zoom: 1.25, tz: 1 }); tools(); buildSpots(); $('#bookb i').hidden = true; $('#lv b').textContent = C.name; $('#lv span').textContent = `Case ${i + 1} · ${C.place}`;
  $('#fade div').insertAdjacentHTML('beforeend', '<button class="btn go">Open your eyes</button>'); $('#bar').remove(); $('#fade .btn').onclick = () => { Snd.init(); fade(null); $('#hud').hidden = false; S.mode = 'play'; busy = false; if (!i) teach(); else G.say(['', 'Someone hid their guesses all over this room.', 'The portraits are watching. Go and hear them out.', 'Water drips behind the wall. Read the plate by the red valve.', 'Do not touch the cloths. Not yet.'][i]); }; $('#fade .btn').focus?.();
  if (i < 4) setTimeout(() => ['_flash', '_warm', '_moon'].forEach(q => { new Image().src = `a/${CASES[i + 1].id + q}.jpg`; }), 9000);
}
async function teach() { const fine = matchMedia('(pointer:fine)').matches; G.say(fine ? 'Drag, or use the arrow keys, to look around.' : 'Drag with your thumb to look around.', 3800); await wait(4300); if (S.mode === 'play') G.say('Bright points show where your light finds something. Touch one.', 4200); await wait(4800); if (S.mode === 'play') G.say('The eye button is a violet lamp. It shows what was written in secret.', 4800); }
const points = s => Math.max(3, 18 - s.hints * 3 - s.wrong * 2 - s.deaths * 2 - Math.min(5, Math.max(0, Math.floor((s.t - CASES[room.i].par) / 60))));
const iqOf = () => 70 + Object.values(save.pts).reduce((a, b) => a + b, 0);
function finish(t) {
  const p = points(stat), i = room.i; save.pts[i] = Math.max(save.pts[i] || 0, p); save.open = Math.max(save.open, i + 2); G.store(); const m = Math.floor(stat.t / 60), s = String(Math.floor(stat.t % 60)).padStart(2, '0'); S.mode = 'done'; $('#hud').hidden = true;
  fade(`<p class="dim">Case ${i + 1} solved</p><h2>${CASES[i].name}</h2><p>${m}:${s} on the clock, ${stat.wrong} wrong ${stat.wrong === 1 ? 'answer' : 'answers'}, ${stat.hints} ${stat.hints === 1 ? 'hint' : 'hints'}, caught ${stat.deaths === 1 ? 'once' : stat.deaths + ' times'}.</p><p style="margin-top:14px;font-size:22px">+${p} of 18 IQ points</p><button class="btn go">Go deeper</button>`, () => start(i + 1));
}
async function finale() {
  S.mode = 'end'; $('#hud').hidden = true; const p = points(stat), nm = esc(save.name || 'you'); save.pts[4] = Math.max(save.pts[4] || 0, p); save.open = 6; G.store(); Snd.play('bell'); const all = save.secrets.length === 5;
  const page = (h, b) => new Promise(r => { fade(h + b.map((x, i) => `<button class="btn ${i ? '' : 'go'}" data-i="${i}" style="margin-right:8px">${x}</button>`).join(''), null); document.querySelectorAll('#fade .btn').forEach(q => q.onclick = () => r(+q.dataset.i)); });
  await page(`<h2>The sixth guest is ${nm}</h2><p>You wrote it yourself, on the empty line, in the wet ink. The letter that brought you here was posted a hundred years ago. It only just arrived.</p>`, ['Turn the card over']);
  const c = await page(`<h2>“Please sit.”</h2><p>The voice is right behind you, and it is polite. The chair is already warm.</p>`, ['Sit down', 'Blow out the candles']);
  if (c === 1) { Snd.play('wrong'); await scareShow(); await page(`<h2>In the dark</h2><p>All the candles go out together. You hear five people stand up. In the morning the cellar holds six chairs, and six cloths. The guest book has a new empty line.</p>`, ['See your score']); }
  else if (all) await page(`<h2>Dinner is served</h2><p>You sit. The cloths fall, one after another, and there is nobody under them. Because you heard all five whispers, you know what to say. You tell her who did it. Eleanor nods, folds her napkin, and for the first time in a hundred years the front door opens by itself.</p>`, ['Walk out']);
  else await page(`<h2>Dinner is served</h2><p>You sit. A cold hand lays a napkin on your lap. Eleanor takes her place, and at last nobody is missing. It is a very long dinner. Perhaps if you had heard all five of her whispers, you would have known what to say.</p>`, ['See your score']);
  const iq = iqOf(), bst = save.best; save.best = Math.max(bst, iq); G.store(); const rank = iq >= 150 ? 'Mastermind. Even she is impressed.' : iq >= 135 ? 'Brilliant detective.' : iq >= 115 ? 'Sharp investigator.' : iq >= 95 ? 'Promising. The house wants you back.' : 'You survived. That counts.';
  await page(`<p class="dim">Your detective IQ</p><div class="iq">${iq}</div><p style="font-size:21px">${rank}</p><p class="dim" style="margin-top:10px">${bst ? `Best so far: ${save.best}. ` : ''}Whispers found: ${save.secrets.length} of 5. This is a game score, not a real IQ test. Every new visit has different puzzles.</p>`, ['Back to the title']); quit();
}
function quit() { S.mode = 'title'; dismiss(); Snd.near(0, 0); $('#panel').hidden = true; $('#hud').hidden = true; $('#title').hidden = false; fade(null); $('#play').textContent = save.open > 1 && save.open < 6 ? 'Continue' : save.open > 5 ? 'Play again' : 'Enter the house'; }

/* ---------- hotspots ---------- */
function buildSpots() {
  document.querySelectorAll('.hs').forEach(e => e.remove()); spots = scene.spots.map(s => { const mk = s.uv && scene.marks.find(m => m.p.join() === s.p.join()); if (mk) s = { ...s, p: [s.p[0], s.p[1], s.p[2] - mk.h * .5 - .02] }; const b = document.createElement('button'); b.className = 'hs' + (s.uv ? ' uv' : ''); b.innerHTML = `<span>${s.n}</span>`; b.setAttribute('aria-label', s.n); const o = { ...s, el: b, d: dirOf(s.p), a: 0 };
    b.onclick = () => { if (busy || S.mode !== 'play' || moved > 9 || o.a < .3) return; Snd.play('click'); b.classList.add('seen'); S.ty = near(Math.atan2(o.d[0], o.d[1]), S.yaw); S.tp = Math.asin(o.d[2]); S.tz = .72; setTimeout(() => { if (S.mode !== 'play' || busy) return; o.f(); if ($('#panel').hidden) setTimeout(() => S.tz = 1, 900); }, calm ? 0 : 420); }; $('#hud').appendChild(b); return o; });
}
const near = (a, b) => { while (a - b > Math.PI) a -= TAU; while (a - b < -Math.PI) a += TAU; return a; };
function placeSpots(W, H) {
  let best = null, bl = .972; for (const o of spots) { const l = dot(o.d, S.aim); if (l > bl && o.a > .3) { bl = l; best = o; } }
  for (const o of spots) { const x = dot(o.d, S.rt), y = dot(o.d, S.up), z = dot(o.d, S.fw); const vis = z > .2 && (o.uv ? S.uv && S.on : true), lit = dot(o.d, S.aim); let t = vis ? clamp((lit - .84) / .1) * (o.uv || S.on ? 1 : .0) : 0; if (S.boost > .5 && vis && !o.uv) t = Math.max(t, .8); o.a = lerp(o.a, t, .15);
    const e = o.el; if (o.a < .02) { if (e.style.visibility !== 'hidden') e.style.visibility = 'hidden'; continue; } e.style.visibility = 'visible'; e.style.opacity = o.a; e.style.pointerEvents = o.a > .3 ? 'auto' : 'none'; e.style.transform = `translate(${((x / z / T[0]) * .5 + .5) * W}px,${(.5 - (y / z / T[1]) * .5) * H}px)`; e.firstChild.style.opacity = o === best ? 1 : 0; }
}

/* ---------- frame ---------- */
let last = 0, dpr = 1, slow = 0;
function size() { const r = Math.min(devicePixelRatio || 1, 2) * (slow > 40 ? .7 : 1); dpr = r; const w = Math.round(innerWidth * r), h = Math.round(innerHeight * r); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } }
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.1, (now - last) / 1000 || 0); if (now - last > 34 && now - last < 200) slow++; else if (slow < 40 && slow > 0) slow -= .3; last = now; if (!room || S.mode === 'title' || !P1) return; step(dt); draw();
}
const keys = {};
function step(dt) {
  S.t += dt; const free = S.mode === 'play' && $('#panel').hidden && !busy;
  if (free) { stat.t += dt; ghostStep(dt); const v = 1.7 * dt * save.sens; if (keys.l) S.ty -= v; if (keys.r) S.ty += v; if (keys.u) S.tp += v * .7; if (keys.d) S.tp -= v * .7; } else if (ghost && S.mode === 'play' && !$('#panel').hidden) stat.t += dt;
  S.tp = clamp(S.tp, -1.05, .95); const k = 1 - Math.exp(-dt * 11); S.yaw = lerp(S.yaw, S.ty, k); S.pitch = lerp(S.pitch, S.tp, k); S.zoom = lerp(S.zoom, S.tz, 1 - Math.exp(-dt * 6)); S.fear = clamp(S.fear);
  Snd.fear(S.fear, dt); $('#fear').style.transform = `translateX(-50%) scaleX(${S.fear})`; S.boost = lerp(S.boost, G.boost, dt * 1.5);
  // camera
  const br = calm ? 0 : 1, y = S.yaw + Math.sin(S.t * .43) * .004 * br, p = S.pitch + Math.sin(S.t * .83) * .005 * br, W = innerWidth, H = innerHeight, as = W / H, tv = (as < 1 ? Math.tan(.66) : Math.tan(.53)) * S.zoom; T = as < 1 ? [tv * as, tv] : [tv * as, tv]; if (as > 2.1) T = [tv * as * .9, tv * .9]; if (T[0] < .33 * S.zoom) { const q = .33 * S.zoom / T[0]; T = [T[0] * q, T[1] * q]; }
  S.fw = [Math.sin(y) * Math.cos(p), Math.cos(y) * Math.cos(p), Math.sin(p)]; S.rt = [Math.cos(y), -Math.sin(y), 0]; S.up = [-Math.sin(y) * Math.sin(p), -Math.cos(y) * Math.sin(p), Math.cos(p)];
  // torch follows the mouse on PC, and lags behind the view a little
  S.ax = lerp(S.ax, S.mx, 1 - Math.exp(-dt * 9)); S.ay = lerp(S.ay, S.my, 1 - Math.exp(-dt * 9)); const lagx = (S.ty - S.yaw) * .35, a = [0, 1, 2].map(i => S.fw[i] + S.rt[i] * (S.ax * T[0] + lagx) + S.up[i] * (S.ay * T[1])), l = Math.hypot(...a); S.aim = a.map(v => v / l);
  // light behaviour
  S.lit = S.lit < 0 ? Math.min(0, S.lit + dt) : Math.max(0, S.lit - dt); const gn = ghost?.on ? .5 + S.fear : S.fear * .4; let f = 1; if (S.lit < 0) f = Math.random() < .5 ? .12 : .8; else if (Math.random() < gn * .05) f = .4; S.flick = lerp(S.flick, f, .5); S.torch = lerp(S.torch, S.on ? 1 : 0, .35);
  S.boltT -= dt; if (S.boltT < 0) { S.bolt = calm ? .4 : 1; S.boltT = 14 + Math.random() * 26; if (free) setTimeout(() => Snd.play('knock'), 900); } S.bolt = Math.max(0, S.bolt - dt * 1.6);
}
function draw() {
  size(); const u = P1.u, [f, w, m, g1, g2] = room.tex, I = room.inf, t = S.t; gl.viewport(0, 0, cv.width, cv.height); gl.disable(gl.BLEND); gl.useProgram(P1.p); const M = [...S.rt, ...S.up, ...S.fw]; gl.uniformMatrix3fv(u.R, false, M); gl.uniform2f(u.T, T[0], T[1]);
  const gi = ghost?.i || 0;[f, w, m, gi ? g2 : g1].forEach((x, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(u['FWMG'[i]], i); });
  gl.uniform1f(u.lod, clamp(Math.log2(f.w / TAU * 2 * T[1] / cv.height), 0, 4)); gl.uniform1f(u.time, t); const tor = S.torch * S.flick; gl.uniform1f(u.torch, S.uv ? 0 : tor); gl.uniform1f(u.uv, S.uv ? tor : 0);
  const fl = .86 + .07 * Math.sin(t * 9.1) + .05 * Math.sin(t * 13.7 + 1) + .05 * Math.sin(t * 3.3), dim = ghost?.on ? lerp(1, .5, ghost.a) : 1; gl.uniform1f(u.fire, fl * dim * (S.uv ? .5 : 1)); const b = S.bolt; gl.uniform1f(u.moon, 1 + 3.2 * b * b * (.6 + .4 * Math.sin(b * 26))); gl.uniform1f(u.fear, S.fear); gl.uniform1f(u.boost, S.boost); gl.uniform1f(u.seed, (t * 60 | 0) % 97 * 7.3);
  gl.uniform3fv(u.aim, S.aim); gl.uniform3fv(u.sc, I.sc); const gr = I.g[gi]; gl.uniform1f(u.ghost, ghost ? ghost.a * (S.lit < 0 && Math.random() < .3 ? .3 : 1) : 0); gl.uniform4f(u.gr, gr[0], 1 - gr[3], gr[1], 1 - gr[2]); gl.uniform3fv(u.gs, I.gs[gi]);
  gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.activeTexture(gl.TEXTURE0);
  if (S.uv && tor > .02) { const q = PQ.u; gl.useProgram(PQ.p); gl.uniformMatrix3fv(q.R, false, M); gl.uniform2f(q.T, T[0], T[1]); gl.uniform3fv(q.aim, S.aim); gl.uniform1f(q.uv, tor); gl.uniform1f(q.time, t); gl.uniform1i(q.D, 0); for (const k of scene.marks) { gl.bindTexture(gl.TEXTURE_2D, k.tex); gl.uniform3f(q.C, k.p[0], k.p[1], k.p[2] - 1.6); gl.uniform3f(q.X, k.r[0], k.r[1], 0); gl.uniform2f(q.S, k.w / 2, k.h / 2); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } }
  const d = PP.u; gl.useProgram(PP.p); gl.uniformMatrix3fv(d.R, false, M); gl.uniform2f(d.T, T[0], T[1]); gl.uniform3fv(d.aim, S.aim); gl.uniform1f(d.time, t); gl.uniform1f(d.torch, tor); gl.uniform1f(d.px, cv.height * .0045); gl.bindBuffer(gl.ARRAY_BUFFER, dust); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.POINTS, 0, 260);
  placeSpots(innerWidth, innerHeight);
}

/* ---------- controls ---------- */
let drag = null, moved = 0; const hud = $('#hud');
addEventListener('pointerdown', e => { if (S.mode !== 'play' || !$('#panel').hidden || e.target.closest('.ic')) return; drag = { x: e.clientX, y: e.clientY, id: e.pointerId }; moved = 0; });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { S.mx = clamp(e.clientX / innerWidth * 2 - 1, -1, 1) * .8; S.my = clamp(1 - e.clientY / innerHeight * 2, -1, 1) * .8; } if (!drag || e.pointerId !== drag.id) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; moved += Math.abs(dx) + Math.abs(dy); const k = 2 * T[1] / innerHeight * (e.pointerType === 'mouse' ? 1.5 : 1.7) * save.sens; S.ty -= dx * k; S.tp += dy * k; });
addEventListener('pointerup', () => { drag = null; }); addEventListener('pointercancel', () => { drag = null; });
addEventListener('wheel', e => { if (S.mode === 'play' && $('#panel').hidden) S.tz = clamp(S.tz + e.deltaY * .0008, .55, 1.15); }, { passive: true });
document.addEventListener('contextmenu', e => { if (e.target === cv || e.target.closest('#hud')) e.preventDefault(); });
const map = { ArrowLeft: 'l', a: 'l', ArrowRight: 'r', d: 'r', ArrowUp: 'u', w: 'u', ArrowDown: 'd', s: 'd' };
addEventListener('keydown', e => { if (e.key === 'Escape' && !$('#panel').hidden) return G.close(); if (S.mode !== 'play' || !$('#panel').hidden || e.target.tagName === 'INPUT') return; const k = map[e.key] || map[e.key.toLowerCase()]; if (k) { keys[k] = 1; e.preventDefault(); } if (e.repeat) return; if (/^f$/i.test(e.key)) flip(); if (/^(e|v)$/i.test(e.key)) violet(); if (/^(j|b)$/i.test(e.key)) casebook(); if (/^h$/i.test(e.key)) hint(); });
addEventListener('keyup', e => { const k = map[e.key] || map[e.key.toLowerCase()]; if (k) keys[k] = 0; }); addEventListener('blur', () => { for (const k in keys) keys[k] = 0; drag = null; });
function tools() { $('#torchb').classList.toggle('on', S.on); $('#uvb').classList.toggle('on', S.uv); $('#torchb').setAttribute('aria-pressed', S.on); $('#uvb').setAttribute('aria-pressed', S.uv); }
function flip() { if (busy) return; S.on = !S.on; Snd.play('click'); tools(); } function violet() { if (busy) return; S.uv = !S.uv; if (S.uv) S.on = true; Snd.play('click'); tools(); }
$('#torchb').onclick = flip; $('#uvb').onclick = violet; $('#bookb').onclick = casebook; $('#hintb').onclick = hint; $('#menub').onclick = menu;
function casebook() { if (busy) return; $('#bookb i').hidden = true; G.panel({ title: 'Casebook', html: G.clues.length ? `<div style="width:100%">${G.clues.map(c => `<p class="cl">${c.t}</p>`).join('')}</div>` : '<p class="dim">Empty. Shine your light around the room and touch what it finds.</p>' }); }
function hint() { if (busy) return; const h = scene.hints, n = stat.hints, t = i => typeof h[i] === 'function' ? h[i]() : h[i]; G.panel({ title: 'Hints', html: `<div style="width:100%">${h.slice(0, n).map((_, i) => `<p class="cl">${t(i)}</p>`).join('')}</div>${n < h.length ? `<p class="dim">${n ? '' : 'Think first. '}Each hint costs 3 IQ points.</p><button class="btn go" id="hh">Show hint ${n + 1} of ${h.length}</button>` : '<p class="dim">That is everything she will let me say.</p>'}`, on(c) { const b = c.querySelector('#hh'); if (b) b.onclick = () => { stat.hints++; hint(); }; } }); }
function menu() { if (busy) return; G.panel({ title: 'Paused', html: `<button class="btn go" id="m1">Back to the room</button><button class="btn" id="m2">Restart this case with new puzzles</button><button class="btn" id="m3">Settings</button><button class="btn" id="m4">Leave the house</button><p class="dim">On a PC: arrow keys or WASD look around, F torch, E violet lamp, J casebook, H hint.</p>`, on(c) { c.querySelector('#m1').onclick = G.close; c.querySelector('#m2').onclick = () => start(room.i); c.querySelector('#m3').onclick = settings; c.querySelector('#m4').onclick = quit; } }); }
function settings() {
  const row = (id, l, v) => `<button class="set" id="${id}"><span>${l}</span><b>${v}</b></button>`, sp = { .7: 'Slow', 1: 'Normal', 1.5: 'Fast' };
  G.panel({ title: 'Settings', html: row('s1', 'Sound', save.sound ? 'On' : 'Off') + row('s2', 'Jump scares', save.scares ? 'On' : 'Off') + row('s3', 'Look speed', sp[save.sens]) + row('s4', 'Full screen', document.fullscreenElement ? 'On' : 'Off') + row('s5', 'Erase progress', save.sure ? 'Sure? Tap again' : 'Erase') + `<details class="dim" style="font-size:15px"><summary style="cursor:pointer;padding:10px 0">Art credits</summary>Characters built on the MakeHuman community base mesh (CC0). Props from Khronos glTF Sample Assets, resized and rendered into the scenes. CC BY 4.0: Barn Lamp and Stained Glass Lamp © Wayfair; Wood Leather Sofa © Darmstadt Graphics Group; A Beautiful Game © ASWF, converted by Ed Mackey. CC0: camera, skull, flowers, lantern.</details>`, on(c) {
    const re = () => { G.store(); settings(); }; c.querySelector('#s1').onclick = () => { save.sound = !save.sound; Snd.set(save.sound); re(); }; c.querySelector('#s2').onclick = () => { save.scares = !save.scares; re(); }; c.querySelector('#s3').onclick = () => { save.sens = { .7: 1, 1: 1.5, 1.5: .7 }[save.sens]; re(); };
    c.querySelector('#s4').onclick = async () => { try { document.fullscreenElement ? await document.exitFullscreen() : await document.documentElement.requestFullscreen(); } catch (e) { c.querySelector('#s4 b').textContent = 'Not available here'; return; } settings(); };
    c.querySelector('#s5').onclick = () => { if (!save.sure) { save.sure = 1; settings(); return; } Object.assign(save, { open: 1, pts: {}, secrets: [], best: 0, met: 0, name: '' }); delete save.sure; re(); quit(); };
  } });
}
function cases() { G.panel({ title: 'Cases', html: `<div class="lvs">${CASES.map((c, i) => `<button data-i="${i}" ${i < save.open ? '' : 'disabled'}><img src="a/t_${c.id}.jpg" alt=""><span><b>${i < save.open ? c.name : 'Locked'}</b><small>${c.place}</small></span><span>${save.pts[i] ? save.pts[i] + '/18' : ''}</span></button>`).join('')}</div><p class="dim">Whispers found: ${save.secrets.length} of 5.${save.best ? ` Best detective IQ: ${save.best}.` : ''}</p>`, on(c) { c.querySelectorAll('.lvs button').forEach(b => b.onclick = () => start(+b.dataset.i)); } }); }
$('#play').onclick = () => { Snd.init(); if (save.open > 5) { save.pts = {}; save.secrets = []; save.open = 1; G.store(); } start(Math.min(save.open, 5) - 1); }; $('#cases').onclick = cases; $('#setb').onclick = settings;
Snd.set(save.sound); delete save.sure; quit(); addEventListener('resize', size);
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); fade('<h2>The lights went out</h2><p>Your device ran low on graphics memory.</p><button class="btn go">Light them again</button>', () => location.reload()); });
try { if (!gl) throw 0; glInit(); } catch (e) { console.error(e); $('#title .lead').textContent = 'This game needs WebGL 2. Please open it in an up-to-date Chrome, Safari, Edge or Firefox.'; $('#play').disabled = true; }
requestAnimationFrame(frame);
