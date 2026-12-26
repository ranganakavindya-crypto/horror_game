// The five cases. Every puzzle is dealt fresh each time a case starts, and always has exactly one answer.
const pick = a => a[Math.random() * a.length | 0], shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0;[a[i], a[j]] = [a[j], a[i]]; } return a; };
const esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const hhmm = m => { m = ((m % 1440) + 1440) % 1440; const h = Math.floor(m / 60), k = h % 12 || 12; return `${k}:${String(m % 60).padStart(2, '0')}`; };
const note = t => `<div class="note"><p class="hand">${t}</p></div>`;

const DEAL = {
  hall() { // [minutes lost per hour, minutes the clock counted, minutes that really passed]
    const [loss, seen, real] = pick([[10, 200, 240], [10, 250, 300], [10, 150, 180], [20, 160, 240], [20, 200, 300], [20, 240, 360], [15, 180, 240], [15, 270, 360], [12, 240, 300]]);
    return { loss, start: 70 - seen, answer: 70 - seen + real, real, seen };
  },
  study() {
    const all = []; for (let a = 0; a < 10; a++) for (let b = 0; b < 10; b++) for (let c = 0; c < 10; c++) if (a !== b && b !== c && a !== c) all.push([a, b, c]);
    const score = (g, k) => { let p = 0, w = 0; g.forEach((d, i) => { if (k[i] === d) p++; else if (k.includes(d)) w++; }); return p * 10 + w; };
    for (; ;) {
      const code = pick(all), cl = []; let left = all;
      for (let n = 0; n < 5; n++) { // choose clues that narrow it down slowly, so all five matter
        const c = Array.from({ length: 30 }, () => pick(all)).map(g => ({ g, s: score(g, code), k: left.filter(x => score(g, x) === score(g, code)).length })).filter(x => x.s < 20 && x.k < left.length);
        if (!c.length) break; c.sort((a, b) => b.k - a.k); const q = n < 4 ? c[Math.min(c.length - 1, c.length >> 1)] : c[c.length - 1]; cl.push(q); left = left.filter(x => score(q.g, x) === q.s);
      }
      if (cl.length === 5 && left.length === 1) return { code, clues: shuffle(cl) };
    }
  },
  dining() {
    const ids = Object.keys(GUESTS), N = i => GUESTS[i].n;
    for (; ;) {
      const st = {}; for (const i of ids) {
        const o = pick(ids.filter(x => x !== i)), o2 = pick(ids.filter(x => x !== i && x !== o));
        st[i] = pick([{ t: `It was ${N(o)}. I saw the glass in that hand.`, f: k => k === o }, { t: `Whatever they tell you, it was not ${N(o)}.`, f: k => k !== o }, { t: 'I never touched her wine.', f: k => k !== i }, { t: `Either ${N(o)} did it, or ${N(o2)} did.`, f: k => k === o || k === o2 },
        { t: 'It was a man. I am certain.', f: k => GUESTS[k].m === 1 }, { t: 'It was a woman who did it.', f: k => GUESTS[k].m === 0 }, { t: `${N(o)} is lying to you.`, o }]);
      }
      if (ids.some(i => st[i].o && st[st[i].o].o)) continue; // no liar-about-a-liar loops
      const truths = k => ids.map(i => st[i].o ? !st[st[i].o].f(k) : st[i].f(k)).filter(Boolean).length, want = pick([1, 1, 4, 2]);
      const ok = ids.filter(k => truths(k) === want); if (ok.length === 1 && ids.filter(i => /never/.test(st[i].t)).length < 3) return { st, want, killer: ok[0] };
    }
  },
  bath() {
    const [a, b, t] = pick([[5, 3, 4], [7, 4, 5], [8, 5, 6], [9, 4, 6], [7, 5, 4], [5, 3, 1]]);
    const seen = new Set(['0,0']), name = ['fill the large jug', 'fill the small jug', 'empty the large jug', 'empty the small jug', 'pour large into small', 'pour small into large']; let q = [[0, 0, []]], path = null; // shortest solution
    while (!path) { const nx = []; for (const [x, y, w] of q) { const p = Math.min(x, b - y), r = Math.min(y, a - x);[[a, y], [x, b], [0, y], [x, 0], [x - p, y + p], [x + r, y - r]].forEach((s, i) => { if (seen.has(s + '')) return; seen.add(s + ''); const v = [...w, name[i]]; if (s[0] === t && !path) path = v; nx.push([...s, v]); }); } q = nx; }
    const par = path.length;
    return { a, b, t, par, path, x: 0, y: 0, n: 0 };
  },
  cellar() { const g = Array(9).fill(1), order = shuffle([0, 1, 2, 3, 4, 5, 6, 7, 8]).slice(0, 4); order.forEach(i => press(g, i)); return { g, order, names: shuffle([...Object.keys(GUESTS)]), power: g.every(x => x) }; }
};
function press(g, i) { const r = i / 3 | 0, c = i % 3; for (const [a, b] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) { const y = r + a, x = c + b; if (y >= 0 && y < 3 && x >= 0 && x < 3) g[y * 3 + x] ^= 1; } }

const SECRETS = [
  'Six places were set. She always meant six.', 'The last letter was posted late. A hundred years late.', 'She is not keeping them in. She is waiting for someone to arrive.',
  'Whoever leaves the circle forgets their own name.', 'She has been trying to show you your chair.'
];

// Each scene returns { spots, marks, hints }. spots are things you can touch, marks are writing that only the violet lamp shows.
const SCENE = {
  hall(G, d) {
    return {
      marks: [{ p: [2.86, .55, 1.82], r: [0, -1], w: 1.0, t: `it loses\n${d.loss} minutes\nevery hour` }, { p: [0, -3.5, 1.45], r: [-1, 0], w: 1.0, t: 'you came in.\nthey all came in.' }],
      spots: [
        { p: [-2.55, .5, .95], n: 'Guest book', f() {
          G.panel({ img: 'c_book', title: 'The guest book', html: `<p>31 October 1926. Five signatures. The sixth line is empty, and the ink beside it is wet.</p><div class="note"><p class="hand">A. Hale<br>Clara Finch<br>S. Rourke<br>Odette Marsh<br>J. Pike</p><input class="nm hand" id="nm" maxlength="18" autocomplete="off" aria-label="Sign your first name" placeholder="sign your first name" value="${esc(G.save.name || '')}"></div><button class="btn go" id="sg">Sign</button>`,
            on(c) { c.querySelector('#sg').onclick = () => { const v = c.querySelector('#nm').value.trim(); if (!v) return; G.save.name = v; G.store(); Snd.play('paper'); G.close(); G.say('The ink dries at once, as if it had been waiting.'); }; } });
        } },
        { p: [1.75, 3.65, .72], n: 'Folded note', f() { G.clue('butler', `The butler set the hall clock right at ${hhmm(d.start)} in the evening.`); G.panel({ title: 'A note from the butler', html: note(`I set the hall clock right at ${hhmm(d.start)} this evening, before the guests sat down. After that nobody touched it. It has never kept good time.`) }); } },
        { p: [2.86, .55, 1.82], n: 'Writing on the wall', uv: 1, f() { G.clue('loss', `The clock loses ${d.loss} minutes every hour.`); G.say(`It loses ${d.loss} minutes every hour. So one real hour moves it only ${60 - d.loss} minutes.`); } },
        { p: [-2.85, .6, 1.95], n: 'Mirror', f() { G.say('Your reflection is a moment late.'); Snd.play('sting'); G.fearUp(.08); } },
        { p: [0, -3.5, 1.45], n: 'Hidden words', uv: 1, f: () => G.secret(0) },
        { p: [2.45, 1.6, 1.9], n: 'Clock', f() {
          G.clue('face', 'The clock shows 1:10 in the morning.');
          G.panel({ img: 'c_clock', title: 'Set the true time', html: `<p>The hands say 1:10. They are wrong. Drag them to the real time and the lock will open.</p><svg class="dial" id="dl" viewBox="-100 -100 200 200" role="slider" tabindex="0" aria-label="Clock hands" aria-valuetext="1:10"></svg><div class="row" style="justify-content:center;width:100%"><button class="btn" id="mn" aria-label="Back ten minutes">−10</button><b id="tm" style="font:400 32px 'IM Fell English',serif;min-width:92px;text-align:center"></b><button class="btn" id="pl" aria-label="Forward ten minutes">+10</button></div><button class="btn go" id="ok">Set the clock</button>`,
            on(c) {
              let m = 70; const s = c.querySelector('#dl'), R = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
              const draw = () => { const pt = (a, r) => [r * Math.sin(a), -r * Math.cos(a)]; let h = '<circle r="97" fill="#c9b48a" stroke="#6d4d1f" stroke-width="5"/>';
                for (let i = 0; i < 60; i++) { const a = i * Math.PI / 30, [x, y] = pt(a, i % 5 ? 87 : 83), [X, Y] = pt(a, 90); h += `<path d="M${x} ${y}L${X} ${Y}" stroke="#231509" stroke-width="${i % 5 ? .8 : 2.4}"/>`; }
                R.forEach((t, i) => { const [x, y] = pt(i * Math.PI / 6, 69); h += `<text x="${x}" y="${y}" transform="rotate(${i * 30} ${x} ${y})" text-anchor="middle" dominant-baseline="central" font-size="17" font-family="IM Fell English,serif" fill="#231509">${t}</text>`; });
                h += `<path d="M-3.5 14L0 -48L3.5 14z" fill="#140c06" transform="rotate(${m / 2})"/><path d="M-2.2 16L0 -78L2.2 16z" fill="#140c06" transform="rotate(${m * 6})"/><circle r="5" fill="#8a5f22"/>`; s.innerHTML = h; c.querySelector('#tm').textContent = hhmm(m); s.setAttribute('aria-valuetext', hhmm(m)); };
              const mv = n => { m = (m + n + 720) % 720; Snd.play('tick'); draw(); }; draw(); c.querySelector('#mn').onclick = () => mv(-10); c.querySelector('#pl').onclick = () => mv(10);
              s.onkeydown = e => { if (/Arrow(Left|Down)/.test(e.key)) mv(-5), e.preventDefault(); if (/Arrow(Right|Up)/.test(e.key)) mv(5), e.preventDefault(); };
              let last = null; const an = e => { const b = s.getBoundingClientRect(); return Math.atan2(e.clientX - b.left - b.width / 2, -(e.clientY - b.top - b.height / 2)) * 30 / Math.PI; };
              s.onpointerdown = e => { s.setPointerCapture(e.pointerId); last = an(e); }; let acc = 0;
              s.onpointermove = e => { if (last === null) return; const a = an(e); let k = a - last; if (k > 30) k -= 60; if (k < -30) k += 60; last = a; acc += k; const st = Math.trunc(acc / 5) * 5; if (st) { acc -= st; m = Math.round(m / 5) * 5; mv(st); } }; s.onpointerup = s.onpointercancel = () => { last = null; };
              c.querySelector('#ok').onclick = () => m === ((d.answer % 720) + 720) % 720 ? G.solved(`The clock counted ${d.seen} minutes. At ${60 - d.loss} minutes an hour, that is ${d.real / 60} real hours. The door unlocks.`) : G.wrong('The clock strikes once, angrily. That is not the time.');
            } });
        } },
        { p: [0, 4.15, 1.2], n: 'Locked door', f() { G.say('Locked. A wire runs from the lock to the clock.'); Snd.play('knock'); } }
      ],
      hints: ['Two things tell you how the clock lies: the note on a chair by the far door, and writing you can only see with the violet lamp.', `From ${hhmm(d.start)} to 1:10 the clock counted ${d.seen} minutes.`, `Each real hour moves it ${60 - d.loss} minutes. ${d.seen} ÷ ${60 - d.loss} = ${d.real / 60} real hours after ${hhmm(d.start)}.`]
    };
  },
  study(G, d) {
    const said = s => ({ 0: 'Nothing here is right.', 1: 'One number is right, but in the wrong place.', 2: 'Two numbers are right, both in the wrong place.', 3: 'All three are right, all in the wrong place.', 10: 'One number is right, and in its place.', 11: 'Two numbers are right. One is in its place, one is not.', 12: 'All three numbers are right, but only one is in its place.' })[s];
    const where = [[[.05, 1.88, .82], 'Papers on the desk'], [[-1.15, -.9, .72], 'Chess table'], [[-2.2, .6, .5], 'Between the cushions'], [[1.75, 3.05, 1.3], 'Old camera'], [[.56, 2.05, .9], 'Skull']];
    const lead = ['Pinned under the diary:', 'Under the black king:', 'Pushed deep into the leather:', 'Rolled up inside the lens:', 'Held between the teeth:'];
    return {
      marks: [{ p: [-2.71, 2.35, 1.85], r: [0, 1], w: 1.05, t: 'no number\ncomes twice' }, { p: [0, -2.84, 1.4], r: [-1, 0], w: .8, t: 'posted\ntoo late' }],
      spots: [...where.map(([p, n], i) => ({ p, n, f() { const c = d.clues[i], g = c.g.join(' '); G.clue('g' + i, `<b style="letter-spacing:.2em">${g}</b> ${said(c.s)}`); G.panel({ img: i < 1 ? 'c_desk' : null, title: lead[i], html: `<div class="note"><p class="hand" style="font-size:44px;letter-spacing:.15em">${g}</p><p class="hand">${said(c.s)}</p></div><p class="dim">Saved in your casebook.</p>` }); } })),
      { p: [-2.71, 2.35, 1.85], n: 'Writing on the wall', uv: 1, f() { G.clue('uniq', 'No number comes twice in the code.'); G.say('No number comes twice. That rules out a lot.'); } },
      { p: [0, -2.84, 1.4], n: 'Hidden words', uv: 1, f: () => G.secret(1) },
      { p: [-2.7, .6, 1.95], n: 'Portrait', f() { G.say('Clara Finch. Her eyes were painted last, in a different hand.'); G.fearUp(.04); } },
      { p: [2.36, 1.2, 1.49], n: 'Safe', f() {
        const w = [0, 0, 0]; G.panel({ img: 'c_safe', title: 'The safe', html: `<p>Three numbers. Your casebook holds every guess you have found.</p><div class="wheels">${w.map((_, i) => `<div class="wh"><button data-i="${i}" data-d="1" aria-label="Number ${i + 1} up">▲</button><b>0</b><button data-i="${i}" data-d="-1" aria-label="Number ${i + 1} down">▼</button></div>`).join('')}</div><button class="btn go" id="ok">Turn the handle</button><div>${G.clues.filter(c => c.k[0] === 'g' || c.k === 'uniq').map(c => `<p class="cl">${c.t}</p>`).join('')}</div>`,
          on(c) { c.querySelectorAll('.wh button').forEach(b => b.onclick = () => { const i = +b.dataset.i; w[i] = (w[i] + +b.dataset.d + 10) % 10; b.parentNode.querySelector('b').textContent = w[i]; Snd.play('tick'); }); c.querySelector('#ok').onclick = () => w.join('') === d.code.join('') ? G.solved(`${d.code.join(' ')}. Inside is a single dinner invitation. It is addressed in fresh ink, and the envelope is empty.`) : G.wrong('The handle does not move. Something behind the books does.'); } });
      } }],
      hints: ['There are five guesses hidden here: the desk, the skull, the chess table, the sofa and the camera.', 'Start with any note that says nothing is right, or with numbers that appear in more than one guess. Cross numbers out first.', `The first number is ${d.code[0]}.`]
    };
  },
  dining(G, d) {
    const ids = ['hale', 'finch', 'rourke', 'marsh', 'pike'], rule = { 1: 'Only one of them tells the truth.', 2: 'Two of them tell the truth. Three lie.', 4: 'Only one of them lies.' }[d.want];
    const nm = (G.save.name || 'You')[0].toUpperCase();
    return {
      marks: [{ p: [-2.76, -.1, 1.9], r: [0, 1], w: 1.7, t: { 1: 'only one\ntells the truth', 2: 'two are honest\nthree are liars', 4: 'only one\nof them lies' }[d.want] }, { p: [0, 5.93, 2.25], r: [1, 0], w: 1.1, t: 'waiting for\nthe last one' }],
      spots: [...ids.map((k, i) => ({ p: [2.7, -.3 + i * .98, 1.95], n: GUESTS[k].n, f() { G.clue('s' + k, `<b>${GUESTS[k].n}:</b> “${d.st[k].t}”`); Snd.play('sting'); G.panel({ img: k, title: GUESTS[k].n, html: `<p class="dim">${GUESTS[k].r[0].toUpperCase() + GUESTS[k].r.slice(1)}. The painted lips move.</p><p style="font-size:23px;line-height:1.4">“${d.st[k].t}”</p>` }); } })),
      { p: [2.7, 4.6, 1.95], n: 'Empty frame', f() { G.panel({ title: 'The sixth frame', html: `<p>No painting. Just black canvas, still tacky. The brass plate has one letter scratched into it.</p><p style="font:400 110px/1 'IM Fell English',serif;align-self:center">${esc(nm)}</p>` }); G.fearUp(.1); } },
      { p: [-2.76, -.1, 1.9], n: 'Writing on the wall', uv: 1, f() { G.clue('rule', rule); G.say(rule); } },
      { p: [0, 5.93, 2.25], n: 'Hidden words', uv: 1, f: () => G.secret(2) },
      { p: [-2.7, 2.3, 2.1], n: 'Eleanor', f() { G.panel({ img: 'widow', title: 'Eleanor Vesper, 1926', html: '<p>Painted the week before the dinner. She looks at you as if she is trying to place your face.</p>' }); } },
      { p: [0, 2.1, .95], n: 'Accuse someone', f() {
        G.panel({ title: 'Who poured the poison?', html: `<p>${G.has('rule') ? rule : 'You do not know yet how many of them are lying. There is something on the wall only the violet lamp shows.'}</p><div class="sus">${ids.map(k => `<button data-k="${k}"><img src="a/${k}.jpg" alt="">${GUESTS[k].n}</button>`).join('')}</div><div>${G.clues.map(c => `<p class="cl">${c.t}</p>`).join('')}</div>`,
          on(c) { c.querySelectorAll('.sus button').forEach(b => b.onclick = () => b.dataset.k === d.killer ? G.solved(`${GUESTS[d.killer].n}'s painting begins to weep. The glass at the head of the table tips over by itself. A door opens somewhere upstairs.`) : G.wrong(`${GUESTS[b.dataset.k].n} smiles. The others laugh. You accused the wrong guest.`)); } });
      } }],
      hints: ['Touch all five portraits to hear them. Then use the violet lamp on the wall left of the fireplace.', 'Pretend one guest is guilty. Count how many statements would be true. Do it for each guest until the count matches the wall.', `It was not ${GUESTS[pick(ids.filter(k => k !== d.killer))].n}.`]
    };
  },
  bath(G, d) {
    return {
      marks: [{ p: [-.12, 3.04, 1.5], r: [1, 0], w: .78, t: `exactly\n${d.t}\nlitres` }, { p: [1.9, -.55, 1.5], r: [0, -1], w: 1.3, t: 'say your name\nsay it again' }],
      spots: [
        { p: [.55, 3.03, 1.4], n: 'Mirror', f() { G.say('Steam, and a handprint on the inside of the glass. A finger has drawn an arrow in it, pointing left.'); } },
        { p: [-.12, 3.04, 1.5], n: 'Writing on the tiles', uv: 1, f() { G.clue('t', `The drain opens for exactly ${d.t} litres.`); G.say(`Exactly ${d.t} litres. Not a drop more.`); } },
        { p: [-1.2, 1.2, .6], n: 'Bathtub', f() { G.say('Something small and metal lies at the bottom. You decide not to reach in.'); Snd.play('drip'); G.fearUp(.06); } },
        { p: [1.5, 2.95, 1.35], n: 'Red valve', f() { G.clue('v', `A plate by the valve: “Weigh the LARGE jug (${d.a} litres) on the hook. Right weight opens drain.”`); G.panel({ title: 'Plate beside the valve', html: note(`Hang the LARGE jug on the hook.<br>The right weight opens the drain.<br>Large jug: ${d.a} litres. Small jug: ${d.b} litres.`) }); } },
        { p: [1.9, -.55, 1.5], n: 'Hidden words', uv: 1, f: () => G.secret(3) },
        { p: [.35, 1.7, .75], n: 'Two jugs', f() {
          const known = G.has('t'); G.panel({ img: 'c_jugs', title: known ? `Get ${d.t} litres in the large jug` : 'Two jugs, no markings', html: `<p class="dim">${known ? 'You can only fill a jug to the top, empty it, or pour one into the other.' : 'You do not know how much you need yet. Someone wrote it where only the violet lamp can see.'}</p><div class="jugs"><div class="jug"><div class="g" style="height:${d.a * 17}px"><div class="w" id="wa"></div><b></b></div>Large, ${d.a} L</div><div class="jug"><div class="g" style="height:${d.b * 17}px"><div class="w" id="wb"></div><b></b></div>Small, ${d.b} L</div></div><div class="ops"><button class="btn" data-o="fa">Fill large</button><button class="btn" data-o="fb">Fill small</button><button class="btn" data-o="ea">Empty large</button><button class="btn" data-o="eb">Empty small</button><button class="btn" data-o="ab">Large → small</button><button class="btn" data-o="ba">Small → large</button></div><div class="row"><button class="btn go" id="ok">Hang the large jug</button><span class="dim" id="ct"></span></div>`,
            on(c) {
              const draw = () => { for (const [i, v, m] of [['a', d.x, d.a], ['b', d.y, d.b]]) { const w = c.querySelector('#w' + i); w.style.height = v / m * 100 + '%'; w.nextElementSibling.textContent = v; } c.querySelector('#ct').textContent = `${d.n} moves`; }; draw();
              c.querySelectorAll('[data-o]').forEach(b => b.onclick = () => { const o = b.dataset.o, p = Math.min(d.x, d.b - d.y), r = Math.min(d.y, d.a - d.x); if (o === 'fa') d.x = d.a; if (o === 'fb') d.y = d.b; if (o === 'ea') d.x = 0; if (o === 'eb') d.y = 0; if (o === 'ab') { d.x -= p; d.y += p; } if (o === 'ba') { d.x += r; d.y -= r; } d.n++; Snd.play('pour'); draw(); });
              c.querySelector('#ok').onclick = () => d.x === d.t ? G.solved(`The hook sinks. The black water drains away. On the bottom lies a key. You did it in ${d.n} moves; the fewest possible is ${d.par}.`) : G.wrong('The hook springs back. Behind you, the tub gulps.');
            } });
        } }
      ],
      hints: ['Read the plate by the red valve, then shine the violet lamp on the tiles left of the mirror.', `Start with both jugs empty: ${d.path.slice(0, 2).join(', then ')}.`, `The shortest way from empty: ${d.path.slice(0, -2).join(', ')}. The last two moves are yours.`]
    };
  },
  cellar(G, d) {
    const sh = [[-2.05, 1.0], [-1.75, 2.65], [-.72, 3.75], [.8, 3.75], [1.8, 2.6]], name = G.save.name || 'You';
    return {
      marks: [{ p: [0, -2.93, 1.5], r: [-1, 0], w: 2.0, t: 'that chair\nis yours' }],
      spots: [
        ...sh.map(([x, y], i) => ({ p: [x * .93, y * .93, 1.12], n: 'Figure', f() { const g = GUESTS[d.names[i]]; G.clue('n' + i, `One of the seated figures is ${g.n}.`); Snd.play('sting'); G.fearUp(.05); G.panel({ img: d.names[i], title: g.n, html: `<p>You lift the edge of the cloth. A name is sewn inside the hem. ${g.n}, ${g.r}. Dressed for a dinner in 1926.</p>` }); } })),
        { p: [2.8, .2, 1.02], n: 'Fuse board', f() {
          G.panel({ img: 'c_fuse', title: 'Light all nine lamps', html: `<p class="dim">Touching a lamp flips it and the lamps next to it.</p><div class="fuse">${d.g.map((v, i) => `<button data-i="${i}" class="${v ? 'on' : ''}" aria-label="Lamp ${i + 1}" aria-pressed="${!!v}"></button>`).join('')}</div>`,
            on(c) { const bs = c.querySelectorAll('.fuse button'); bs.forEach((b, i) => b.onclick = () => { if (d.power) return; press(d.g, i); const k = d.order.indexOf(i); k < 0 ? d.order.push(i) : d.order.splice(k, 1); Snd.play('click'); bs.forEach((q, j) => { q.className = d.g[j] ? 'on' : ''; q.setAttribute('aria-pressed', !!d.g[j]); }); if (d.g.every(x => x)) { d.power = true; Snd.play('right'); G.boost = 1; G.clue('pw', 'The lamps are on. There is a card on the sixth chair.'); setTimeout(() => { G.close(); G.say('Light floods the cellar. There is a card on the empty chair.'); }, 900); } }); } });
        } },
        { p: [0, -2.93, 1.5], n: 'Hidden words', uv: 1, f: () => G.secret(4) },
        { p: [.12, 2.25, .62], n: 'Empty chair', f() {
          if (!d.power) { G.say('There is a card on the seat, but it is too dark to read. The fuse board is on the right wall.'); return; }
          const opt = shuffle([...Object.keys(GUESTS).slice(0, 4).map(k => GUESTS[k].n), 'Eleanor Vesper', 'You']);
          G.panel({ img: 'c_chair', title: 'Whose chair is this?', html: `<p>The card says: <i>Reserved for the guest who came late.</i> Think about the house. The signature, the empty frame, the letter that was posted too late.</p><div class="ops">${opt.map(o => `<button class="btn" data-o="${o}">${o === 'You' ? esc(name === 'You' ? 'Me' : name) : o}</button>`).join('')}</div>`,
            on(c) { c.querySelectorAll('[data-o]').forEach(b => b.onclick = () => b.dataset.o === 'You' ? G.finale() : G.wrong('Under their cloths, five heads turn towards you. That guest already has a chair.')); } });
        } }
      ],
      hints: ['First get the power back. The fuse board is on the right-hand wall.', () => d.power ? 'Lift all five cloths. Every name from 1926 is already sitting down. So who is late?' : `Try lamp ${['top left', 'top middle', 'top right', 'middle left', 'centre', 'middle right', 'bottom left', 'bottom middle', 'bottom right'][d.order[0]]}. It is part of the shortest answer.`, () => d.power ? 'Who signed the sixth line in the guest book?' : `The lamps to touch, in any order: ${d.order.map(i => ['top left', 'top middle', 'top right', 'middle left', 'centre', 'middle right', 'bottom left', 'bottom middle', 'bottom right'][i]).join(', ')}.`]
    };
  }
};
