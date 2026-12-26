// 探險決策工具：① 開日誌 ② 換界石與碑牌 ③ 場內路線。資料（EX）由 atlas_pages.py 產生。
(() => {
  const $ = id => document.getElementById(id);
  function el(tag, cls, text, on) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (on) e.onclick = on;
    return e;
  }
  function ico(name, cls) {                       // 遊戲圖示；name 是 web/icons 裡的檔名或符文中文名
    const i = el('img', 'ex-i' + (cls ? ' ' + cls : ''));
    i.src = `icons/${EX.ico[name] || name}.webp`; i.alt = ''; i.loading = 'lazy';
    return i;
  }
  const KEY = 'poe2-expedition';
  const saved = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch { /* 不能存就算了 */ } };

  let timer;
  function toast(text, ms = 2000) {
    $('cxToast').textContent = text; $('cxToast').classList.add('on');
    clearTimeout(timer); timer = setTimeout(() => $('cxToast').classList.remove('on'), ms);
  }
  async function copy(rx) {
    const t = el('textarea', 'cx-tmp'); t.value = rx; document.body.append(t); t.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch { /* 改用新的方式 */ }
    t.remove();
    if (!ok) try { await navigator.clipboard.writeText(rx); ok = true; } catch { /* 兩種都被擋 */ }
    toast(ok ? '已複製，到倉庫按 Ctrl+F 貼上' : `複製被擋，請手動選取：${rx}`, ok ? 2000 : 12000);
  }
  function seg(box, items, get, set, dots) {           // 一排單選按鈕；items: [[值, 文字, 提示]]
    const draw = () => box.replaceChildren(...items.map(([v, text, tip]) => {
      const b = el('button', v === get() ? 'on' : '', text, () => { set(v); draw(); });
      if (dots && dots[v]) b.prepend(ico(dots[v]));
      b.setAttribute('aria-pressed', v === get()); if (tip) b.title = tip;
      return b;
    }));
    draw(); return draw;
  }

  // ── 分頁 ──
  const panes = [...document.querySelectorAll('.ex-pane')], tabs = [...document.querySelectorAll('.ex-steps button')];
  function show(s) {
    panes.forEach(p => { p.hidden = p.dataset.p !== s; });
    tabs.forEach(b => { b.classList.toggle('on', b.dataset.s === s); b.setAttribute('aria-selected', b.dataset.s === s); });
    saved.step = s; save();
    if (s === '3') draw();
  }
  tabs.forEach(b => { b.prepend(ico({ 1: 'logbook', 2: 'waystone', 3: 'det' }[b.dataset.s])); b.onclick = () => show(b.dataset.s); });

  // ── ① 開日誌 ──
  const picked = new Set(saved.rum || []);
  let style = saved.style || 'c';
  const islandScore = o => {
    if (o.k !== 'b') return o[style];
    const b = EX.boss[o.b];
    return !b || !b.n ? 1 : b.n >= 100 ? 4 : b.n >= 30 ? 3 : 2;
  };
  const GRADE = ['不掉物品', '低', '看需求', '中', '高', '最優先'];
  function verdict() {
    const list = EX.isl.filter(o => picked.has(o.i)).map(o => ({ ...o, s: islandScore(o) })).sort((a, b) => b.s - a.s);
    if (!list.length) return $('exVerdict').replaceChildren();
    const best = list[0].s, box = el('div', 'ex-res');
    const head = el('div', 'ex-v ' + (best >= 4 ? 'go' : best === 3 ? 'ok' : 'no'), best >= 4 ? '開' : best === 3 ? '可以開' : '不值得開');
    const ol = el('ol', 'ex-order');
    list.forEach(o => {
      const li = el('li'), b = EX.boss[o.b];
      li.append(ico(o.k === 'b' ? 'boss' : o.k === 'x' ? 'logbook' : 'chest'), el('b', '', o.i), el('span', 'cat' + (o.s >= 4 ? ' hot' : ''), GRADE[o.s]),
        el('span', 'muted', b && b.n ? `${o.d}｜${b.n} 場掉 1 顆回本` : o.d));
      ol.append(li);
    });
    const tips = [];
    const bosses = list.filter(o => o.k === 'b'), nx = list.filter(o => o.k === 'x').length;
    if (list.some(o => o.s === 5)) tips.push(['saga-olroth', '先關掉頭目傳奇，免得把殞空荒原蓋掉。']);
    if (nx >= 4) tips.push(['saga-aldur', `探險島有 ${nx} 座：手上有阿德爾的傳奇，現在用最划算。`]);
    if (bosses.length) tips.push(['boss', `已經有頭目島（${bosses.map(o => o.d.slice(2)).join('、')}），不用再花頭目傳奇。`]);
    else if (best < 4) {
      const [name, b] = Object.entries(EX.boss).filter(([, v]) => v.n).sort((a, c) => c[1].n - a[1].n)[0] || [];
      if (b) tips.push([EX.sagaIco[name] || 'boss', `想打頭目：帶${b.saga}指定${name}，每場約 ${b.cost}，${b.n} 場掉 1 顆就回本。`]);
    }
    if (best < 3) tips.push(['saga-aldur', '傳言太差：0.5.5 時每用一次傳奇會重抽傳言，1.0 還沒驗證。']);
    const ul = el('ul', 'tips ex-tips'); tips.forEach(([i, t]) => { const li = el('li'); li.append(ico(i), el('span', '', t)); ul.append(li); });
    box.append(head, el('p', 'note', '照這個順序打：'), ol, ul);
    $('exVerdict').replaceChildren(box);
  }
  function rumours() {
    $('exRum').replaceChildren(...EX.isl.map(o => {
      const b = el('button', 'cx-chip' + (picked.has(o.i) ? ' sel' : ''), o.r, () => {
        picked.has(o.i) ? picked.delete(o.i) : picked.add(o.i);
        saved.rum = [...picked]; save(); rumours(); verdict();
      });
      b.title = `${o.i}：${o.d}`; b.setAttribute('aria-pressed', picked.has(o.i));
      return b;
    }), el('button', 'cx-link', '清除', () => { picked.clear(); saved.rum = []; save(); rumours(); verdict(); }));
  }
  seg($('exStyle'), [['c', '寶箱型'], ['u', '符文型']], () => style, v => { style = v; saved.style = v; save(); verdict(); });

  // ── ② 換界石與碑牌 ──
  const range = (a, first) => a === 9 ? '9' : a === 0 || (first && a === 1) ? '\\d' : `[${a}-9]`;
  const any = k => k > 2 ? `\\d{${k}}` : '\\d'.repeat(k);
  function atLeast(n, digits) {                  // 大於等於 n 的寫法；digits 是最多幾位數
    const s = String(n), L = s.length, out = [];
    let cut = L - 1;
    while (cut > 0 && s[cut] === '0') cut--;
    for (let i = cut; i >= 0; i--) {
      const from = +s[i] + (i === cut ? 0 : 1);
      if (from > 9) continue;
      const tail = L - 1 - i, head = range(from, i === 0);
      out.push(s.slice(0, i) + (head === '\\d' ? any(tail + 1) : head + any(tail)));
    }
    for (let k = L + 1; k <= digits; k++) out.push(any(k));
    return out.length > 1 ? `(${out.join('|')})` : out[0];
  }
  // 勾選狀態：{詞綴名: 門檻或 true}
  function build(kind, on, all) {
    const want = [], avoid = [];
    EX.mods[kind].forEach(([name, pat, , digits, bad]) => {
      if (!(name in on)) return;
      (bad ? avoid : want).push(pat.replace('{n}', () => atLeast(on[name], digits)));
    });
    const base = {irr: '輻照'}[kind];  // 輻照碑牌的詞綴別種碑牌也有，先限定種類；探險碑牌的詞綴是專屬的，不加以免超過 50 字
    const parts = (base && (want.length || avoid.length) ? [`"${base}"`] : []).concat(avoid.length ? [`"!${avoid.join('|')}"`] : []);
    if (want.length) parts.push(...(all ? want.map(w => `"${w}"`) : [`"${want.join('|')}"`]));
    return parts.join(' ');
  }
  let scene = saved.scene || 0;
  const picks = saved.picks || {};               // picks[情境][種類] = {on, all}
  function state(kind) {
    const sc = EX.scen[scene], key = `${scene}.${kind}`;
    if (!picks[key]) {
      const on = {};
      (kind === 'ws' ? sc.ws : sc.tb).forEach(n => { const m = EX.mods[kind].find(x => x[0] === n); if (m) on[n] = m[2] ?? true; });
      picks[key] = { on, all: false };
    }
    return picks[key];
  }
  function modCard(kind, title) {
    const st = state(kind), card = el('div', 'card ex-mod');
    const out = el('code', 'ex-out'), len = el('span', 'muted'), allBtn = el('button', 'cp');
    const refresh = () => {
      const rx = build(kind, st.on, st.all);
      out.textContent = rx || '先勾選詞綴';
      len.textContent = rx ? `${rx.length} 字` : ''; len.className = rx.length > 50 ? 'down' : 'muted';
      if (rx.length > 50) len.textContent += '，太長，少選一個';
      const wants = EX.mods[kind].filter(m => !m[4] && m[0] in st.on).length;
      allBtn.hidden = wants < 2; allBtn.textContent = st.all ? '全部都有才亮' : '有任一個就亮';
      saved.picks = picks; save();
    };
    allBtn.onclick = () => { st.all = !st.all; refresh(); };
    const rows = EX.mods[kind].map(([name, , def, digits, bad, hint]) => {
      const r = el('div', 'ex-mrow' + (bad ? ' bad' : '')), box = el('input'), lab = el('label');
      box.type = 'checkbox'; box.checked = name in st.on;
      lab.append(box, el('span', '', (bad ? '避開 ' : '') + name)); r.append(lab);
      if (hint) r.append(el('small', 'muted', hint));
      if (def != null) {
        const top = 10 ** digits - 1, step = top > 9 && def >= 10 ? 5 : 1, num = el('input');
        const set = v => { st.on[name] = Math.min(top, Math.max(1, v)); num.value = st.on[name]; box.checked = true; refresh(); };
        num.type = 'text'; num.inputMode = 'numeric'; num.value = st.on[name] ?? def; num.setAttribute('aria-label', `${name} 至少多少`);
        num.oninput = () => { const v = parseInt(num.value, 10); if (v > 0) { st.on[name] = Math.min(top, v); box.checked = true; refresh(); } };
        const wrap = el('span', 'cx-num');
        wrap.append(el('button', '', '−', () => set((+num.value || def) - step)), num, el('button', '', '＋', () => set((+num.value || def) + step)));
        r.append(wrap, el('small', 'muted', '以上'));
        box.onchange = () => { box.checked ? st.on[name] = +num.value || def : delete st.on[name]; refresh(); };
      } else box.onchange = () => { box.checked ? st.on[name] = true : delete st.on[name]; refresh(); };
      return r;
    });
    const act = el('div', 'cx-act');
    act.append(el('button', 'cx-main', '複製', () => { const rx = build(kind, st.on, st.all); if (rx) copy(rx); }), allBtn, len,
      el('button', 'cx-link', '還原預設', () => { delete picks[`${scene}.${kind}`]; mods(); }));
    const h = el('h3', '', title); h.prepend(ico(kind === 'ws' ? 'waystone' : kind === 'exp' ? 'tablet' : 'irr', 'lg'));
    card.append(h, ...rows, out, act);
    refresh();
    return card;
  }
  function mods() {
    const sc = EX.scen[scene];
    $('exMods').replaceChildren(modCard('ws', '換界石'), modCard(sc.tab, sc.tab === 'exp' ? '探險碑牌' : '輻照碑牌'));
  }
  seg($('exScen'), EX.scen.map((s, i) => [i, s.name, s.note]), () => scene, v => { scene = v; saved.scene = v; save(); mods(); });

  // ── ③ 場內路線 ──
  // 座標以畫布寬 1000 為單位。pts: {t, x, y, slots, crown[], reward, skip}
  const TYPES = { det: ['引爆器', '#ffffff', '起'], rem: ['遺物', '#c35dff', '遺'], cur: ['通貨箱', '#f0c83c', '通'],
    chest: ['寶箱', '#6fa8dc', '箱'], map: ['換界石箱', '#7fd6c2', '界'], uniq: ['傳奇箱', '#ff9a4a', '傳'], gen: ['問號箱', '#b9b9b9', '？'], poi: ['地標', '#58b7ff', '標'], cave: ['入口', '#9ad0ff', '入'], big: ['大旗', '#ff4a4a', '旗'], small: ['小旗', '#ff9d9d', '小'] };
  // 各打法的基礎分數：[通貨箱, 寶箱, 大旗, 小旗, 遺物每一波, 換界石箱, 傳奇箱, 問號箱, 入口]；箱子之間的高低是自訂的相對優先度，沒有掉落表可對
  const BASE = { u: [8, 3, 8, 2, 5, 3, 4, 3, 6], c: [12, 4, 3, 1, 1, 5, 6, 4, 6], l: [6, 2, 12, 3, 3, 2, 3, 2, 4] };
  const BOX = { cur: 0, chest: 1, map: 5, uniq: 6, gen: 7, cave: 8 };
  const REWARD = [0, 15, 60];
  const P = Object.assign({ pts: [], R: 40, D: 80, N: 10, mode: 'u', dn: 'keep', gt: false, seeds: false, poi: true }, saved.plan || {});
  let tool = 'rem', sel = -1, img = null, H = 600, plan = null, undo = [];
  const cv = $('exCv'), g = cv.getContext('2d');
  const runeW = Object.fromEntries(EX.runes);
  const weight = r => (r in runeW ? runeW[r] : EX.other) * (P.dn === 'double' ? 1.25 : 1);
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

  // 找總分最高的引爆順序。狀態＝(最後一顆的位置, 已炸開的標點)，同狀態只留分數最高的，所以在不截斷時是最佳解。
  // limit：每一層最多留幾個狀態。標點多時狀態會爆量，整頁卡死甚至當掉，所以依炸藥數量壓在大約半秒內算完（超過就是近似解）。
  function solve(P, limit = Math.max(150, Math.round(6000 / P.N))) {
    const det = P.pts.find(p => p.t === 'det'), T = P.pts.filter(p => p.t !== 'det');
    if (!det || !T.length || T.length > 30) return { err: !det ? '先標出引爆器' : !T.length ? '標出遺物、寶箱或旗子' : '標點太多，最多 30 個' };
    const skip = T.reduce((m, p, i) => p.skip ? m | 1 << i : m, 0);
    const cover = q => T.reduce((m, p, i) => dist(p, q) <= P.R + 1e-6 ? m | 1 << i : m, 0);
    // 候選位置：每個標點、兩兩中點、三個一組的重心；炸到的東西相同的只留一個
    const seen = new Map();
    const cand = q => { const m = cover(q); if (m && !(m & skip) && !seen.has(m)) seen.set(m, { x: q.x, y: q.y, m }); };
    T.forEach(cand);
    for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
      if (dist(T[i], T[j]) > 2 * P.R) continue;
      cand({ x: (T[i].x + T[j].x) / 2, y: (T[i].y + T[j].y) / 2 });
      for (let k = j + 1; k < T.length; k++) cand({ x: (T[i].x + T[j].x + T[k].x) / 3, y: (T[i].y + T[j].y + T[k].y) / 3 });
    }
    const C = [...seen.values()], base = BASE[P.mode], poiAll = T.reduce((m, p, i) => p.t === 'poi' && !p.skip ? m | 1 << i : m, 0);
    // 炸開 add 這批標點能拿幾分；before 是之前已炸開的
    function gain(before, add) {
      const after = before | add, runes = new Set();
      let done = 0;
      if (P.dn !== 'none') T.forEach((p, i) => { if (p.t === 'rem' && after >> i & 1) (p.crown || []).forEach(r => runes.add(r)); });
      T.forEach((p, i) => { if (p.t === 'rem' && before >> i & 1) done++; });
      let w = 0; runes.forEach(r => { w += weight(r); });
      const mult = Math.max(.2, 1 + w), flag = 1 + (P.seeds ? .5 * runes.size : 0);
      let s = 0;
      T.forEach((p, i) => {
        if (!(add >> i & 1)) return;
        if (p.t === 'rem') s += REWARD[p.reward || 0] + base[4] * ((p.slots || 3) - 1) * mult * (1 + (P.gt ? .5 * done : 0));
        else if (p.t === 'big' || p.t === 'small') s += base[p.t === 'big' ? 2 : 3] * mult * (P.mode === 'l' ? flag : 1);
        else if (p.t in BOX) s += base[BOX[p.t]] * mult;
      });
      // 地標（例如先行者地脈）要全部炸到才有用：炸齊的那一顆給一筆很大的分數，等於「炸得齊就一定去」
      if (P.poi && poiAll && (after & poiAll) === poiAll && (before & poiAll) !== poiAll) s += 1000;
      return s;
    }
    // 從 from 走到候選 c：距離超過放置距離就中途補炸藥，補的那幾顆也會炸開東西
    function move(from, mask, c) {
      const h = Math.max(1, Math.ceil(dist(from, c) / P.D - 1e-9)), steps = [];
      let m = mask, s = 0;
      for (let j = 1; j <= h; j++) {
        const q = j === h ? c : { x: from.x + (c.x - from.x) * j / h, y: from.y + (c.y - from.y) * j / h };
        const cm = j === h ? c.m : cover(q);
        if (cm & skip) return null;
        const add = cm & ~m;
        s += add ? gain(m, add) : 0; m |= add;
        steps.push({ x: q.x, y: q.y, add });
      }
      return { h, m, s, steps };
    }
    const layers = Array.from({ length: P.N + 1 }, () => new Map());
    layers[0].set('s', { last: det, m: 0, s: 0, prev: null, steps: [] });
    let best = layers[0].get('s'), bestN = 0, cut = false;
    const t0 = performance.now();
    for (let u = 0; u < P.N; u++) {
      if (performance.now() - t0 > 300) limit = Math.min(limit, 60);   // 算太久就只留最好的幾條，不能讓頁面卡住
      let L = [...layers[u].values()];
      if (L.length > limit) { L.sort((a, b) => b.s - a.s); L.length = limit; cut = true; }
      for (const st of L) C.forEach((c, ci) => {
        if (!(c.m & ~st.m)) return;
        const mv = move(st.last, st.m, c);
        if (!mv || u + mv.h > P.N) return;
        const key = ci + '|' + mv.m, ns = st.s + mv.s, old = layers[u + mv.h].get(key);
        if (old && old.s >= ns) return;
        const nx = { last: c, m: mv.m, s: ns, prev: st, steps: mv.steps };
        layers[u + mv.h].set(key, nx);
        if (ns > best.s + 1e-9) { best = nx; bestN = u + mv.h; }
      });
    }
    const steps = [];
    for (let st = best; st; st = st.prev) steps.unshift(...st.steps);
    return { steps, score: best.s, used: bestN, mask: best.m, T, exact: !cut, det, poi: !poiAll || !P.poi ? null : (best.m & poiAll) === poiAll };
  }

  const names = (T, mask) => T.map((p, i) => mask >> i & 1 ? label(p) : null).filter(Boolean);
  const label = p => p.t === 'rem' ? `遺物${p.crown && p.crown.length ? '（' + p.crown.join('、') + '）' : ''}` : TYPES[p.t][0];

  // 各種標點的形狀
  function shape(t, x, y, r) {
    g.beginPath();
    if (t === 'det') { g.moveTo(x, y - r); g.lineTo(x + r, y); g.lineTo(x, y + r); g.lineTo(x - r, y); }
    else if (t === 'rem') for (let i = 0; i < 6; i++) g.lineTo(x + r * Math.sin(i * Math.PI / 3), y - r * Math.cos(i * Math.PI / 3));
    else if (t in BOX) g.roundRect(x - r * .9, y - r * .75, r * 1.8, r * 1.5, 4);
    else { g.moveTo(x - r * .55, y + r); g.lineTo(x - r * .55, y - r); g.lineTo(x + r, y - r * .45); g.lineTo(x - r * .55, y + .1 * r); }
    g.closePath();
  }
  const pics = {};
  function pic(name) {                            // 畫布用的圖示；載入完成後重畫
    const f = EX.ico[name] || name;
    if (!pics[f]) { const i = new Image(); i.onload = () => draw(); i.src = `icons/${f}.webp`; pics[f] = i; }
    return pics[f].complete && pics[f].naturalWidth ? pics[f] : null;
  }
  function marker(p, on) {
    const [, color] = TYPES[p.t], r = p.t === 'small' ? 14 : p.t === 'rem' ? 24 : 19, im = pic(p.t);
    g.save();
    if (on) { g.strokeStyle = '#fff'; g.lineWidth = 2; g.setLineDash([4, 4]); g.beginPath(); g.arc(p.x, p.y, r + 6, 0, 7); g.stroke(); g.setLineDash([]); }
    g.fillStyle = 'rgba(10,10,13,.78)'; g.beginPath(); g.arc(p.x, p.y, r + 2, 0, 7); g.fill();
    g.lineWidth = 2; g.strokeStyle = p.skip ? '#6b6b6b' : color; g.shadowColor = color; g.shadowBlur = p.skip ? 0 : on ? 18 : 9; g.stroke(); g.shadowBlur = 0;
    if (im) { if (p.skip) g.filter = 'grayscale(1) brightness(.6)'; g.drawImage(im, p.x - r, p.y - r, r * 2, r * 2); g.filter = 'none'; }
    else { shape(p.t, p.x, p.y, r * .6); g.fillStyle = color; g.fill(); }
    if (p.skip) { g.strokeStyle = '#ff5a4a'; g.lineWidth = 3; g.beginPath(); g.moveTo(p.x - r * .6, p.y - r * .6); g.lineTo(p.x + r * .6, p.y + r * .6); g.moveTo(p.x + r * .6, p.y - r * .6); g.lineTo(p.x - r * .6, p.y + r * .6); g.stroke(); }
    g.restore();
    if (p.t !== 'rem' || p.skip) return;
    tag(`${p.slots || 3} 孔`, p.x + r + 16, p.y - r + 2, '#e9c9ff', 'rgba(60,25,85,.92)');
    const cr = p.crown || [], w = 22;                 // 金框符文畫在遺物下方
    cr.forEach((name, i) => {
      const x = p.x - cr.length * w / 2 + i * w, y = p.y + r + 6, ri = pic(name);
      g.fillStyle = 'rgba(10,10,13,.85)'; g.beginPath(); g.arc(x + w / 2, y + w / 2, w / 2, 0, 7); g.fill();
      g.strokeStyle = '#f0d283'; g.lineWidth = 1.2; g.stroke();
      if (ri) g.drawImage(ri, x + 2, y + 2, w - 4, w - 4);
    });
    if (p.reward === 2) tag('必拿', p.x, p.y - r - 14, '#17130a', '#f0d283');
  }
  const shade = hex => '#' + [1, 3, 5].map(i => Math.round(parseInt(hex.slice(i, i + 2), 16) * .55).toString(16).padStart(2, '0')).join('');
  function tag(text, x, y, color, bg) {
    g.font = '600 12px system-ui'; g.textAlign = 'center'; g.textBaseline = 'middle';
    const w = g.measureText(text).width + 12;
    g.fillStyle = bg; g.beginPath(); g.roundRect(x - w / 2, y - 9, w, 18, 9); g.fill();
    g.fillStyle = color; g.fillText(text, x, y + 1);
  }
  function arrow(a, b, color) {                   // 線段中間畫一個箭頭
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2, t = Math.atan2(b.y - a.y, b.x - a.x);
    if (dist(a, b) < 34) return;
    g.save(); g.translate(mx, my); g.rotate(t); g.fillStyle = color;
    g.beginPath(); g.moveTo(7, 0); g.lineTo(-5, -5.5); g.lineTo(-5, 5.5); g.closePath(); g.fill(); g.restore();
  }
  function draw() {
    const dpr = Math.min(3, window.devicePixelRatio || 1);
    cv.width = 1000 * dpr; cv.height = H * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (img) { g.drawImage(img, 0, 0, 1000, H); g.fillStyle = 'rgba(8,9,12,.42)'; g.fillRect(0, 0, 1000, H); }
    else {                                        // 沒有截圖：暗色底加上點陣
      const bg = g.createRadialGradient(500, H / 2, 60, 500, H / 2, 640);
      bg.addColorStop(0, '#1f1b14'); bg.addColorStop(1, '#0f1014');
      g.fillStyle = bg; g.fillRect(0, 0, 1000, H);
      g.fillStyle = 'rgba(200,162,74,.13)';
      for (let x = 20; x < 1000; x += 40) for (let y = 20; y < H; y += 40) g.fillRect(x - 1, y - 1, 2, 2);
      if (!P.pts.length) {
        g.textAlign = 'center'; g.textBaseline = 'middle';
        g.fillStyle = '#c8a24a'; g.font = '600 24px system-ui'; g.fillText('Ctrl+V 貼上探險截圖', 500, H / 2 - 14);
        g.fillStyle = '#8e8a80'; g.font = '15px system-ui'; g.fillText('或直接在這裡點出引爆器、遺物和寶箱的位置', 500, H / 2 + 20);
      }
    }
    const steps = plan && plan.steps || [], det = P.pts.find(p => p.t === 'det');
    if (det && !steps.length) {                   // 還沒有路線：畫出第一顆能放多遠、能炸多大
      g.setLineDash([7, 7]); g.lineWidth = 1.5; g.strokeStyle = 'rgba(255,255,255,.45)';
      g.beginPath(); g.arc(det.x, det.y, P.D, 0, 7); g.stroke(); g.setLineDash([]);
      g.strokeStyle = 'rgba(240,210,131,.7)'; g.beginPath(); g.arc(det.x, det.y, P.R, 0, 7); g.stroke();
      tag('放置距離', det.x, det.y - P.D, '#e7e3d8', 'rgba(20,22,28,.9)'); tag('爆炸範圍', det.x, det.y - P.R, '#17130a', '#f0d283');
    }
    steps.forEach(s => {                          // 爆炸圈：有炸到東西的才上色，過路的只畫細圈
      if (s.add) {
        const f = g.createRadialGradient(s.x, s.y, P.R * .15, s.x, s.y, P.R);
        f.addColorStop(0, 'rgba(240,210,131,.05)'); f.addColorStop(1, 'rgba(240,210,131,.2)');
        g.fillStyle = f; g.beginPath(); g.arc(s.x, s.y, P.R, 0, 7); g.fill();
        g.lineWidth = 1.5; g.strokeStyle = 'rgba(240,210,131,.8)'; g.stroke();
      } else {
        g.setLineDash([4, 6]); g.lineWidth = 1; g.strokeStyle = 'rgba(240,210,131,.35)';
        g.beginPath(); g.arc(s.x, s.y, P.R, 0, 7); g.stroke(); g.setLineDash([]);
      }
    });
    let prev = det;
    g.lineCap = 'round'; g.lineJoin = 'round';
    steps.forEach(s => {                          // 路徑：先畫暗色外框再畫金線，在截圖上也看得清楚
      g.lineWidth = 6; g.strokeStyle = 'rgba(10,10,12,.7)'; g.beginPath(); g.moveTo(prev.x, prev.y); g.lineTo(s.x, s.y); g.stroke();
      g.lineWidth = 2.5; g.strokeStyle = '#f0d283'; g.stroke();
      arrow(prev, s, '#f0d283'); prev = s;
    });
    P.pts.forEach((p, i) => marker(p, i === sel));
    steps.forEach((s, i) => {                     // 順序編號放在炸藥位置；有標點擋住就往上移
      const near = P.pts.find(p => dist(p, s) < 30), y = near ? s.y - (near.t === 'rem' ? 44 : 38) - (near.reward === 2 ? 20 : 0) : s.y;
      g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 6;
      g.fillStyle = s.add ? '#f0d283' : '#3a3324'; g.beginPath(); g.arc(s.x, y, 12, 0, 7); g.fill(); g.shadowBlur = 0;
      g.lineWidth = 1.5; g.strokeStyle = '#17130a'; g.stroke();
      g.fillStyle = s.add ? '#17130a' : '#c8a24a'; g.font = '700 13px system-ui'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(i + 1, s.x, y + 1);
    });
  }

  function result() {
    plan = solve(P);
    const box = $('exPlan');
    if (plan.err) { box.replaceChildren(el('p', 'note', plan.err)); return draw(); }
    const ol = el('ol', 'ex-order');
    plan.steps.forEach(s => {
      const li = el('li'), n = names(plan.T, s.add);
      if (!n.length) li.append(ico('bomb'), el('span', 'muted', '過路，補一顆'));
      plan.T.forEach((p, i) => { if (s.add >> i & 1) { li.append(ico(p.t), el('span', '', TYPES[p.t][0])); (p.t === 'rem' && p.crown || []).forEach(r => li.append(ico(r))); } });
      ol.append(li);
    });
    const left = plan.T.filter((p, i) => !p.skip && !(plan.mask >> i & 1)).length;
    const runes = [...new Set(plan.T.flatMap((p, i) => p.t === 'rem' && plan.mask >> i & 1 ? p.crown || [] : []))];
    box.replaceChildren(el('h3', '', `用 ${plan.used} / ${P.N} 顆炸藥`), ol,
      el('p', 'note', [left ? `炸不到 ${left} 個` : '全部炸到', plan.poi === true && '地標炸齊', plan.poi === false && '炸藥不夠炸齊地標，這條路線先不管它', !plan.exact && '組合太多，這是近似解'].filter(Boolean).join('｜')));
    if (runes.length) { const r = el('p', 'ex-inh', '繼承'); runes.forEach(x => { r.append(ico(x, 'lg'), el('b', '', x)); }); box.append(r); }
    draw();
  }
  let later;
  const changed = () => { saved.plan = P; save(); editor(); draw(); clearTimeout(later); later = setTimeout(result, 150); };   // 拖滑桿、連續標點時不要每一下都重算
  const snap = () => { undo.push(JSON.stringify(P.pts)); if (undo.length > 50) undo.shift(); };

  function editor() {
    const p = P.pts[sel], box = $('exEdit');
    if (!p || p.t !== 'rem') return box.replaceChildren();
    const card = el('div', 'card ex-ed');
    const slots = el('div', 'ex-row'), sbox = el('div', 'ex-seg');
    seg(sbox, [2, 3, 4, 5, 6, 7, 8, 9].map(n => [n, String(n)]), () => p.slots || 3, v => { p.slots = v; changed(); });
    slots.append(el('span', 'muted', '孔數'), sbox);
    const crown = el('div', 'cx-chips'), has = r => (p.crown || []).includes(r);
    const flip = r => { snap(); p.crown = has(r) ? p.crown.filter(x => x !== r) : [...(p.crown || []), r]; changed(); };
    const chip = r => { const c = el('button', 'cx-chip ex-rune' + (has(r) ? ' sel' : '') + (r === '生命' ? ' no' : ''), r, () => flip(r)); c.prepend(ico(r)); return c; };
    crown.append(...EX.runes.map(([r]) => chip(r)));
    const more = el('details', 'ex-others'), mc = el('div', 'cx-chips');
    more.open = EX.others.some(has); more.ontoggle = () => { saved.others = more.open; save(); };
    if (saved.others) more.open = true;
    mc.append(...EX.others.map(chip)); more.append(el('summary', '', '其他符文'), mc);
    const rw = el('div', 'ex-row'), rbox = el('div', 'ex-seg');
    seg(rbox, [[0, '普通'], [1, '不錯'], [2, '必拿']], () => p.reward || 0, v => { p.reward = v; changed(); });
    rw.append(el('span', 'muted', '獎勵'), rbox);
    const sk = el('label', 'ex-chk'), sb = el('input'); sb.type = 'checkbox'; sb.checked = !!p.skip;
    sb.onchange = () => { p.skip = sb.checked; changed(); }; sk.append(sb, el('span', '', '打不過，不要炸到'));
    const eh = el('h3', '', '這顆遺物'); eh.prepend(ico('rem', 'lg'));
    card.append(eh, slots, el('p', 'note', '金框（會傳下去）的符文'), crown, more, rw, sk);
    box.replaceChildren(card);
  }

  function settings() {
    const box = $('exSet'), num = (text, key, min, max, step, tip) => {
      const r = el('label', 'ex-row'), i = el('input'), v = el('b', '', P[key]);
      i.type = 'range'; i.min = min; i.max = max; i.step = step; i.value = P[key]; if (tip) r.title = tip;
      i.oninput = () => { P[key] = +i.value; v.textContent = P[key]; changed(); };
      r.append(el('span', 'muted', text), i, v);
      return r;
    };
    const mode = el('div', 'ex-seg'), dn = el('div', 'ex-seg');
    seg(mode, [['u', '符文型'], ['c', '寶箱型'], ['l', '刷日誌']], () => P.mode, v => { P.mode = v; changed(); });
    seg(dn, [['keep', '沒點'], ['double', '加倍'], ['none', '無']], () => P.dn, v => { P.dn = v; changed(); });
    const row = (text, node) => { const r = el('div', 'ex-row'); r.append(el('span', 'muted', text), node); return r; };
    const chk = (text, key) => {
      const l = el('label', 'ex-chk'), i = el('input'); i.type = 'checkbox'; i.checked = P[key];
      i.onchange = () => { P[key] = i.checked; changed(); }; l.append(i, el('span', '', text));
      return l;
    };
    box.replaceChildren(row('打法', mode), num('炸藥數量', 'N', 1, 40, 1), num('爆炸範圍', 'R', 20, 250, 5, '調到和遊戲裡的爆炸圈一樣大'),
      num('放置距離', 'D', 20, 400, 5, '調到和引爆器外圈一樣大'), row('孤注一擲', dn), chk('站穩腳跟', 'gt'), chk('播下的種子', 'seeds'), chk('炸齊地標', 'poi'));
  }

  seg($('exTools'), Object.entries(TYPES).map(([k, v]) => [k, v[0]]), () => tool, v => { tool = v; },
    Object.fromEntries(Object.keys(TYPES).map(k => [k, k])));
  const at = e => { const r = cv.getBoundingClientRect(), k = 1000 / r.width; return { x: (e.clientX - r.left) * k, y: (e.clientY - r.top) * k }; };
  const hit = q => P.pts.findIndex(p => dist(p, q) <= 22);
  let drag = -1, moved = false;
  cv.onpointerdown = e => {
    if (e.button === 2) return;
    const q = at(e), i = hit(q);
    cv.setPointerCapture(e.pointerId);
    if (i >= 0) { sel = drag = i; moved = false; snap(); editor(); draw(); return; }
    snap();
    if (tool === 'det') P.pts = P.pts.filter(p => p.t !== 'det');
    P.pts.push(tool === 'rem' ? { t: tool, ...q, slots: 3, crown: [], reward: 0 } : { t: tool, ...q });
    sel = P.pts.length - 1; changed();
  };
  cv.onpointermove = e => { if (drag < 0) return; Object.assign(P.pts[drag], at(e)); moved = true; draw(); };
  cv.onpointerup = () => { if (drag >= 0 && moved) changed(); else if (drag >= 0) undo.pop(); drag = -1; };
  cv.oncontextmenu = e => { e.preventDefault(); const i = hit(at(e)); if (i >= 0) { snap(); P.pts.splice(i, 1); sel = -1; changed(); } };
  $('exUndo').onclick = () => { if (undo.length) { P.pts = JSON.parse(undo.pop()); sel = -1; changed(); } };
  $('exReset').onclick = () => { snap(); P.pts = []; sel = -1; changed(); };
  function load(file) {
    if (!file) return;
    const im = new Image();
    im.onload = () => { img = im; H = Math.round(1000 * im.height / im.width); draw(); autoMark(); };
    im.src = URL.createObjectURL(file);
  }
  // ── 自動辨識：拿遊戲的小地圖圖示當樣板，在截圖上逐格比對（遮罩後的正規化相關係數）──
  const FIND = { rem: .7, det: .7, cur: .7, cur2: .7, chest: .72, map: .65, uniq: .6, gen: .7, poi: .7, cave: .88, big: .72 };   // 各圖示要多像才算數（用 1.0 的實際截圖量的）
  const SAME = { cur2: 'cur' };                   // 通貨箱有兩種圖示，算同一種
  const loadPic = name => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = `icons/${name}.webp`; });
  async function detect(source, opt = {}) {
    let hN, wN, px;
    const found = [], res = h => {                 // 把截圖縮放到高度 h 再比對
      hN = Math.round(h); wN = Math.round(hN * source.width / source.height);
      const c = document.createElement('canvas'); c.width = wN; c.height = hN;
      const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(source, 0, 0, wN, hN);
      px = x.getImageData(0, 0, wN, hN).data;
    };
    res(opt.hN || 480);
    const scan = async (types, sizes) => { for (const [type, need] of types) {
      const tpl = await loadPic(type); if (!tpl) continue;
      for (const sz of sizes) {              // 圖示約占畫面高度的 3–4%
        const t = document.createElement('canvas'); t.width = t.height = sz;
        const tx = t.getContext('2d'); tx.drawImage(tpl, 0, 0, sz, sz);
        const td = tx.getImageData(0, 0, sz, sz).data, off = [], tv = [];
        for (let i = 0; i < sz * sz; i++) if (td[i * 4 + 3] > 128) { off.push(((i / sz | 0) * wN + i % sz) * 4); tv.push(td[i * 4], td[i * 4 + 1], td[i * 4 + 2]); }
        const n = off.length, mean = [0, 1, 2].map(k => tv.reduce((a, v, i) => i % 3 === k ? a + v : a, 0) / n);
        let tn = 0; for (let i = 0; i < tv.length; i++) { tv[i] -= mean[i % 3]; tn += tv[i] * tv[i]; }
        tn = Math.sqrt(tn);
        const ncc = (off, tv, tn) => (X, y) => {
          const o = (y * wN + X) * 4, n = off.length;
          let a = 0, b = 0, d = 0, aa = 0, dot = 0;
          for (let i = 0, j = 0; i < n; i++, j += 3) {
            const q = o + off[i], r = px[q], g2 = px[q + 1], b2 = px[q + 2];
            a += r; b += g2; d += b2; aa += r * r + g2 * g2 + b2 * b2; dot += r * tv[j] + g2 * tv[j + 1] + b2 * tv[j + 2];
          }
          return dot / (Math.sqrt(Math.max(1e-6, aa - (a * a + b * b + d * d) / n)) * tn);   // 樣板已減平均，不必再減視窗平均
        };
        const score = ncc(off, tv, tn);
        // 粗篩：只拿樣板每 3 個像素的 1 個先算一次，差太多的位置直接跳過
        const off3 = off.filter((_, i) => i % 3 === 0), tv3 = [];
        off3.forEach((_, i) => tv3.push(tv[i * 9] + mean[0], tv[i * 9 + 1] + mean[1], tv[i * 9 + 2] + mean[2]));
        const m3 = [0, 1, 2].map(k => tv3.reduce((a, v, i) => i % 3 === k ? a + v : a, 0) / off3.length);
        let tn3 = 0; for (let i = 0; i < tv3.length; i++) { tv3[i] -= m3[i % 3]; tn3 += tv3[i] * tv3[i]; }
        const rough = ncc(off3, tv3, Math.sqrt(tn3));
        for (let y = 0; y <= hN - sz; y += 2) for (let X = 0; X <= wN - sz; X += 2) {
          if (rough(X, y) < need - .7) continue;
          let sc = score(X, y), bx = X, by = y;
          if (sc < need - .4) continue;
          // 每 2 格掃一次會錯過最像的位置，差不多像的再往旁邊 1 格找最高分
          for (const [dx, dy] of [[1, 0], [0, 1], [1, 1], [-1, 0], [0, -1], [-1, -1], [1, -1], [-1, 1]]) {
            const x2 = X + dx, y2 = y + dy;
            if (x2 < 0 || y2 < 0 || x2 > wN - sz || y2 > hN - sz) continue;
            const s2 = score(x2, y2); if (s2 > sc) { sc = s2; bx = x2; by = y2; }
          }
          if (sc >= need) found.push({ t: SAME[type] || type, s: sc, x: bx + sz / 2, y: by + sz / 2, sz });
        }
        await new Promise(r => setTimeout(r));      // 讓畫面有機會更新
      }
    } };
    let sizes = opt.sizes;
    if (!sizes) {
      // 圖示大小隨解析度和介面縮放而變。先在小圖上用遺物和通貨箱試各種大小，找出圖示多大；
      // 再把截圖縮放到圖示約 18 格（太小會亂認）才比對全部種類。
      await scan([['rem', .6], ['cur2', .6], ['cur', .6]], [10, 11, 12, 13, 14, 15, 16, 17, 19, 21]);
      const first = found.sort((p, q) => q.s - p.s)[0];
      if (!first) return [];
      found.length = 0; res(Math.min(1400, hN * 18 / first.sz));
      sizes = [17, 18, 19];                         // 各種圖示實際大小差一點點
    }
    await scan(Object.entries(opt.find || FIND), sizes);
    found.sort((p, q) => q.s - p.s);
    const keep = [];
    for (const f of found) {
      if (f.t === 'det' && keep.some(k => k.t === 'det')) continue;
      if (keep.every(k => Math.hypot(k.x - f.x, k.y - f.y) > 14)) keep.push(f);
    }
    return keep.map(f => ({ t: f.t, x: f.x * 1000 / wN, y: f.y * 1000 / wN, s: f.s, sz: f.sz, icon: f.sz * 1000 / wN }));
  }
  async function autoMark() {
    if (!img) return toast('先貼上或選一張截圖');
    $('exHint').textContent = '辨識中，大約 10 秒…';
    const got = await detect(img);
    snap();
    got.forEach(f => { if (P.pts.every(p => dist(p, f) > 20)) P.pts.push(f.t === 'rem' ? { t: 'rem', x: f.x, y: f.y, slots: 3, crown: [], reward: 0 } : { t: f.t, x: f.x, y: f.y }); });
    // 爆炸範圍和放置距離跟著圖示大小走：先抓保守的 2 倍和 4 倍（還沒有實測值，寧可小），之後仍可用滑桿調
    if (got.length) { const ic = got[0].icon, r5 = v => Math.max(20, Math.round(v / 5) * 5); P.R = r5(ic * 2); P.D = r5(ic * 4); }
    const cnt = t => got.filter(f => f.t === t).length;
    $('exHint').textContent = got.length ? `找到 ${got.length} 個（遺物 ${cnt('rem')}、通貨箱 ${cnt('cur')}、換界石箱 ${cnt('map')}、傳奇箱 ${cnt('uniq')}、其他箱 ${cnt('chest') + cnt('gen')}、地標 ${cnt('poi')}、入口 ${cnt('cave')}、大旗 ${cnt('big')}${cnt('det') ? '、引爆器' : ''}）。範圍已依圖示大小設為 ${P.R}／${P.D}。漏掉或認錯的請手動補、右鍵刪除。`
      : '沒有認出圖示，請確認截圖符合下面的規範，或手動標點。';
    sel = -1; changed();
  }
  $('exAuto').onclick = autoMark;
  $('exFile').onchange = e => load(e.target.files[0]);
  addEventListener('paste', e => { const f = [...(e.clipboardData?.items || [])].find(i => i.type.startsWith('image/')); if (f) { load(f.getAsFile()); show('3'); } });
  addEventListener('keydown', e => { if (e.ctrlKey && e.key === 'z' && !$('exCv').closest('[hidden]')) { e.preventDefault(); $('exUndo').click(); } });

  window.expedition = { solve, build, atLeast, islandScore, detect };   // 給測試用
  rumours(); verdict(); mods(); settings(); result();
  show(saved.step || '3');
})();
