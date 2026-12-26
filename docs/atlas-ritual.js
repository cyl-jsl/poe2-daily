// 祭祀決策工具，分頁照遊玩順序：看到祭壇 → 打完開商店 → 開圖前 → 點天賦。資料（RT）由 atlas_ritual.py 產生。
(() => {
  const $ = id => document.getElementById(id);
  function el(tag, cls, text, on) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (on) e.onclick = on;
    return e;
  }
  function ico(name, cls) {                       // 遊戲圖示；name 是 web/icons/ritual 裡的檔名，w: 開頭的在 web/icons
    const i = el('img', 'ex-i' + (cls ? ' ' + cls : ''));
    i.src = name.startsWith('w:') ? `icons/${name.slice(2)}.webp` : `icons/ritual/${name}.webp`; i.alt = ''; i.loading = 'lazy';
    return i;
  }
  function tm(text, k) {                          // 專有名詞，滑過或點一下顯示一句說明（樣式在 style.css 的 .tm）
    const t = el('span', 'tm', text); t.tabIndex = 0; t.dataset.tip = RT.tips[k || text]; return t;
  }
  const KEY = 'poe2-ritual';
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
  function seg(box, items, get, set) {           // 一排單選按鈕；items: [[值, 文字, 提示, 圖示]]
    const draw = () => box.replaceChildren(...items.map(([v, text, tip, pic]) => {
      const b = el('button', v === get() ? 'on' : '', text, () => { set(v); draw(); });
      if (pic) b.prepend(ico(pic));
      b.setAttribute('aria-pressed', v === get()); if (tip) b.title = tip;
      return b;
    }));
    draw(); return draw;
  }
  function stepper(get, set, step, min, max, label) {   // − 數字 ＋
    const wrap = el('span', 'cx-num'), num = el('input');
    const put = v => { v = Math.min(max, Math.max(min, Math.round(v) || 0)); set(v); num.value = v; };
    num.type = 'text'; num.inputMode = 'numeric'; num.value = get(); num.setAttribute('aria-label', label);
    num.oninput = () => { const v = parseInt(num.value.replace(/[^\d]/g, ''), 10); if (v >= min) set(Math.min(max, v)); else if (!num.value) set(min); };
    num.onblur = () => { num.value = get(); };
    wrap.append(el('button', '', '−', () => put(get() - step)), num, el('button', '', '＋', () => put(get() + step)));
    return wrap;
  }
  const money = v => v == null ? '' : v >= 1 ? `${v.toFixed(1)} 神聖石` : RT.xd ? `${(v * RT.xd).toFixed(v * RT.xd >= 10 ? 0 : 1)} 崇高石` : `${v.toFixed(2)} 神聖石`;

  // ── 分頁 ──
  const panes = [...document.querySelectorAll('.rt-pane')], tabs = [...document.querySelectorAll('.rt-steps button')];
  function show(s) {
    panes.forEach(p => { p.hidden = p.dataset.p !== s; });
    tabs.forEach(b => { b.classList.toggle('on', b.dataset.s === s); b.setAttribute('aria-selected', b.dataset.s === s); });
    saved.step = s; save();
  }
  tabs.forEach(b => {
    const t = b.textContent; b.textContent = '';
    b.append(ico({ altar: 'altar', shop: 'omen-of-whittling', map: 'tablet', tree: 'book' }[b.dataset.s]), el('span', '', t));
    b.setAttribute('role', 'tab'); b.onclick = () => show(b.dataset.s);
  });

  // ── ① 天賦 ──
  let goal = saved.goal || 0;
  const got = new Set(saved.got || []);
  function nodes() {
    const g = RT.goals[goal], ol = el('ol', 'rt-nodes');
    g.o.forEach(k => {
      const n = RT.nodes[k], li = el('li', got.has(k) ? 'done' : ''), lab = el('label'), box = el('input');
      box.type = 'checkbox'; box.checked = got.has(k);
      box.onchange = () => { box.checked ? got.add(k) : got.delete(k); saved.got = [...got]; save(); li.classList.toggle('done', box.checked); left(); };
      const text = el('span', 'rt-nt'); text.append(el('b', '', n.n));
      if (n.l) { const c = el('span', 'cat'); c.append(n.l.includes('無名之儀') ? tm(n.l, '無名之儀') : n.l); text.append(c); }
      text.append(el('small', 'muted', n.d));
      lab.append(box, ico(n.i, 'lg'), text); li.append(lab); ol.append(li);
    });
    const head = el('p', 'note'), left = () => {
      const next = g.o.find(k => !got.has(k));
      head.textContent = next ? `下一個點：${RT.nodes[next].n}` : '這個目標的都點完了';
    };
    left();
    $('rtNodes').replaceChildren(head, ol);
  }
  seg($('rtGoal'), RT.goals.map((g, i) => [i, g.n, g.d]), () => goal, v => { goal = v; saved.goal = v; save(); nodes(); });
  function choice(box, title, pic, items, key, fmt) {      // 天賦裡要自己選的選項
    let v = saved[key] ?? 0;
    const h = el('h3', '', title), s = el('div', 'ex-seg'), out = el('p', 'rt-pick');
    h.prepend(ico(pic, 'lg'));
    const draw = () => out.replaceChildren(...fmt(items[v]));
    seg(s, items.map((it, i) => [i, it[0]]), () => v, x => { v = x; saved[key] = x; save(); draw(); });
    draw(); box.replaceChildren(h, s, out);
  }
  choice($('rtInvig'), '重振活力的獻祭', 'n-invig', RT.invig, 'invig', it => [el('span', 'muted', '選這個：'), el('b', '', it[1])]);
  choice($('rtWoe'), '旅者之禮', 'n-woe', RT.woe.map(w => [w[1], w[0]]), 'woe',
    it => [el('span', 'muted', '選 '), el('b', '', it[1]), el('span', 'muted', '，配散播黑暗：傳奇 50% 是這些部位')]);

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
  function build(kind, on, all) {                // on: {詞綴名: 門檻或 true}
    const want = [], avoid = [];
    RT.mods[kind].forEach(([name, pat, , digits, bad]) => {
      if (!(name in on)) return;
      (bad ? avoid : want).push(pat.replace('{n}', () => atLeast(on[name], digits)));
    });
    const parts = avoid.length ? [`"!${avoid.join('|')}"`] : [];
    if (kind === 'tab' && parts.length + want.length) parts.unshift('"祭祀"');  // 通用詞綴每種碑牌都有，先限定種類
    if (want.length) parts.push(...(all ? want.map(w => `"${w}"`) : [`"${want.join('|')}"`]));
    return parts.join(' ');
  }
  let scene = saved.scene || 0;
  const picks = saved.picks || {};               // picks[開法.種類] = {on, all}
  function state(kind) {
    const sc = RT.scen[scene], key = `${scene}.${kind}`;
    if (!picks[key]) {
      const on = {};
      sc[kind].forEach(n => { const m = RT.mods[kind].find(x => x[0] === n); if (m) on[n] = m[2] ?? true; });
      picks[key] = { on, all: false };
    }
    return picks[key];
  }
  function modCard(kind, title, pic) {
    const st = state(kind), card = el('div', 'card ex-mod');
    const out = el('code', 'ex-out'), len = el('span', 'muted'), allBtn = el('button', 'cp');
    const refresh = () => {
      const rx = build(kind, st.on, st.all);
      out.textContent = rx || '先勾選詞綴';
      len.textContent = rx ? `${rx.length} 字` : ''; len.className = rx.length > 50 ? 'down' : 'muted';
      if (rx.length > 50) len.textContent += '，超過 50，少選一個';
      const wants = RT.mods[kind].filter(m => !m[4] && m[0] in st.on).length;
      allBtn.hidden = wants < 2; allBtn.textContent = st.all ? '全部都有才亮' : '有任一個就亮';
      saved.picks = picks; save();
    };
    allBtn.onclick = () => { st.all = !st.all; refresh(); };
    const rows = RT.mods[kind].map(([name, , def, digits, bad, hint]) => {
      const r = el('div', 'ex-mrow' + (bad ? ' bad' : '')), box = el('input'), lab = el('label');
      box.type = 'checkbox'; box.checked = name in st.on;
      lab.append(box, el('span', '', (bad ? '避開 ' : '') + name)); r.append(lab);
      if (hint) r.append(el('small', 'muted', hint));
      if (def != null) {
        const top = 10 ** digits - 1, step = top > 9 && def >= 10 ? 5 : 1;
        let val = st.on[name] ?? def;
        r.append(stepper(() => val, v => { val = v; st.on[name] = v; box.checked = true; refresh(); }, step, 1, top, `${name} 至少多少`), el('small', 'muted', '以上'));
        box.onchange = () => { box.checked ? st.on[name] = val : delete st.on[name]; refresh(); };
      } else box.onchange = () => { box.checked ? st.on[name] = true : delete st.on[name]; refresh(); };
      return r;
    });
    const act = el('div', 'cx-act');
    act.append(el('button', 'cx-main', '複製', () => { const rx = build(kind, st.on, st.all); if (rx) copy(rx); }), allBtn, len,
      el('button', 'cx-link', '還原預設', () => { delete picks[`${scene}.${kind}`]; mods(); }));
    const h = el('h3', '', title); h.prepend(ico(pic, 'lg'));
    card.append(h, ...rows, out, act);
    refresh();
    return card;
  }
  function mods() { $('rtMods').replaceChildren(modCard('ws', '換界石', 'w:waystone'), modCard('tab', '祭祀碑牌', 'tablet')); }
  seg($('rtScen'), RT.scen.map((s, i) => [i, s.name, s.note]), () => scene, v => { scene = v; saved.scene = v; save(); mods(); });

  // ── ③ 祭壇順序 ──
  const score = Object.fromEntries(RT.near.map(n => [n[0], n[3]]));
  let altars = saved.altars || [[], [], []];
  function order(list) {                         // 周圍的怪分數高的先開；同分照原本順序
    return list.map((a, i) => ({ i, s: a.reduce((t, k) => t + (score[k] || 0), 0) })).sort((a, b) => b.s - a.s || a.i - b.i);
  }
  function altarUI() {
    const box = el('div', 'rt-altars');
    altars.forEach((a, i) => {
      const card = el('div', 'card rt-altar'), h = el('h3', '', `祭壇 ${'ABCD'[i]}`), chips = el('div', 'cx-chips');
      h.prepend(ico('altar', 'lg'));
      RT.near.forEach(([k, name, pic]) => {
        const c = el('button', 'cx-chip ex-rune' + (a.includes(k) ? ' sel' : ''), name, () => {
          altars[i] = a.includes(k) ? a.filter(x => x !== k) : [...a, k]; saved.altars = altars; save(); altarUI();
        });
        c.prepend(ico(pic)); c.setAttribute('aria-pressed', a.includes(k)); chips.append(c);
      });
      card.append(h, chips); box.append(card);
    });
    const bar = el('div', 'cx-act'), n = el('div', 'ex-seg');
    seg(n, [[3, '3 座'], [4, '4 座']], () => altars.length, v => { altars = v === 4 ? [...altars, []].slice(0, 4) : altars.slice(0, 3); saved.altars = altars; save(); altarUI(); });
    bar.append(n, el('button', 'cx-link', '下一張圖，清空', () => { altars = altars.map(() => []); saved.altars = altars; save(); altarUI(); }));
    $('rtAltars').replaceChildren(el('p', 'note', '點每座祭壇圈內或拉得進圈內的怪。'), bar, box);
    const o = order(altars), res = el('div', 'ex-res');
    if (!o[0].s) res.append(el('p', 'note', '都沒有特別的怪：照路線順著打，路上遇到稀有怪就拉進下一座的圈內。'));
    else {
      const line = el('p', 'rt-order');
      o.forEach((x, j) => { if (j) line.append(el('span', 'muted', '→')); line.append(el('b', x.s ? 'hot' : '', 'ABCD'[x.i])); });
      res.append(el('span', 'ex-v go', '先開 ' + 'ABCD'[o[0].i]), line);
    }
    $('rtOrder').replaceChildren(res);
  }

  // ── ④ 商店 ──
  // W：貢禮、還能重骰幾次、重骰一次多少、重骰後至少留多少、低於多少不拿（神聖石）、多少以上買不起就推遲
  const W = Object.assign({ t: 0, r: 1, c: 1000, k: 1500, min: 0.05, defer: 1 }, saved.wallet || {});
  let cart = saved.cart || [];                   // [{n, i, v(神聖石), c(貢禮)}]
  // 決定買哪些：扣掉重骰費與保留後，在預算內挑總價最高的組合（項目少，直接試所有組合）
  function decide(W, cart) {
    const canReroll = W.r > 0 && W.t - W.c >= W.k;         // 重骰完還留得住保留額才重骰
    const budget = W.t - (canReroll ? W.c + W.k : 0);
    const ok = cart.map((x, i) => ({ ...x, i })).filter(x => x.c > 0 && x.v >= W.min).slice(0, 16);
    let best = 0, bestV = 0, bestC = 0;
    for (let m = 1; m < 1 << ok.length; m++) {
      let c = 0, v = 0;
      for (let j = 0; j < ok.length; j++) if (m >> j & 1) { c += ok[j].c; v += ok[j].v; }
      if (c <= budget && (v > bestV + 1e-9 || (Math.abs(v - bestV) < 1e-9 && c < bestC))) { best = m; bestV = v; bestC = c; }
    }
    const buy = new Set(ok.filter((x, j) => best >> j & 1).map(x => x.i));
    const verdict = cart.map((x, i) => buy.has(i) ? 'buy' : !(x.c > 0) ? 'ask' : x.v >= W.defer ? 'defer' : 'skip');
    const left = W.t - bestC, reroll = W.r > 0 && left - W.c >= W.k;
    return { verdict, spent: bestC, value: bestV, left, reroll, after: reroll ? left - W.c : left };
  }
  const VERDICT = { buy: ['買', 'go'], defer: ['推遲', 'ok'], skip: ['跳過', 'no'], ask: ['填貢禮', 'no'] };
  function wallet() {
    const row = (pic, text, node, tip) => { const r = el('div', 'ex-row rt-wrow'), l = el('span', 'rt-wl'); if (tip) r.title = tip; l.append(text); r.append(ico(pic), l, node); return r; };
    const set = k => v => { W[k] = v; saved.wallet = W; save(); plan(); };
    const h = el('h3', '', '現在的貢禮'); h.prepend(ico('altar-done', 'lg'));
    const more = el('details', 'rt-adv'), thr = k => {
      const i = el('input', 'rt-in'); i.type = 'text'; i.inputMode = 'decimal'; i.value = W[k]; i.setAttribute('aria-label', '神聖石');
      i.oninput = () => { const v = parseFloat(i.value); if (v >= 0) set(k)(v); };
      const w = el('span', 'rt-unit'); w.append(i, el('small', 'muted', '神聖石')); return w;
    };
    more.append(el('summary', '', '門檻'),
      row('altar', '重骰一次', stepper(() => W.c, set('c'), 50, 0, 99999, '重骰一次多少貢禮'), '預設 1,000；碑牌有減免就照遊戲顯示的改'),
      row('audience', '重骰後至少留', stepper(() => W.k, set('k'), 500, 0, 99999, '重骰後至少留多少貢禮'), '留給下一頁推遲高價物用'),
      row('omen-of-refreshment', '低於這個價不拿', thr('min')),
      row('omen-of-chance', '這個價以上買不起就推遲', thr('defer')));
    $('rtWallet').replaceChildren(h,
      row('altar-done', tm('貢禮'), stepper(() => W.t, set('t'), 500, 0, 999999, '現在有多少貢禮')),
      row('n-reroll', tm('還能重骰', '重骰'), stepper(() => W.r, set('r'), 1, 0, 20, '還能重骰幾次')), more);
  }
  function chips() {
    const inCart = n => cart.some(x => x.n === n);
    const add = o => { inCart(o.n) ? cart = cart.filter(x => x.n !== o.n) : cart.push({ n: o.n, i: o.i, v: o.v || 0, c: 0, t: o.t }); changed(); };
    $('rtOmens').replaceChildren(...RT.omens.map(o => {
      const c = el('button', 'cx-chip ex-rune rt-om' + (inCart(o.n) ? ' sel' : ''), o.n.replace('之兆', ''), () => add(o));
      c.prepend(ico(o.i)); if (o.v) c.append(el('small', o.v >= W.defer && !o.t ? 'rt-hot' : 'muted', money(o.v) + (o.t ? '？' : '')));
      c.title = o.n + (o.t ? '（成交少，價格不可靠）' : ''); c.setAttribute('aria-pressed', inCart(o.n));
      return c;
    }), el('button', 'cx-chip new', '＋ 傳奇或其他', () => { cart.push({ n: '', i: '', v: 0, c: 0, x: 1 }); changed(); }),
      el('button', 'cx-link', '換頁，清空', () => { cart = []; changed(); }));
  }
  function cartUI() {
    const box = el('div', 'rt-cart');
    cart.forEach((x, i) => {
      const r = el('div', 'rt-crow'), name = el('span', 'rt-cn'), tag = el('span', 'ex-v rt-tag');
      tag.dataset.i = i;
      if (x.x) {
        const n = el('input', 'rt-in rt-name'); n.type = 'text'; n.placeholder = '名稱'; n.value = x.n; n.setAttribute('aria-label', '名稱');
        n.oninput = () => { x.n = n.value; saved.cart = cart; save(); };
        name.append(n);
      } else { name.append(ico(x.i), el('b', '', x.n)); if (x.t) name.append(el('span', 'cat rt-thin', '成交少')); }
      const v = el('input', 'rt-in'); v.type = 'text'; v.inputMode = 'decimal'; v.value = x.v ? +x.v.toFixed(3) : ''; v.placeholder = '市價'; v.setAttribute('aria-label', `${x.n || '這個'} 市價（神聖石）`);
      v.oninput = () => { x.v = parseFloat(v.value) || 0; saved.cart = cart; save(); plan(); };
      const c = el('input', 'rt-in rt-cost'); c.type = 'text'; c.inputMode = 'numeric'; c.value = x.c || ''; c.placeholder = '貢禮'; c.setAttribute('aria-label', `${x.n || '這個'} 要多少貢禮`);
      c.oninput = () => { x.c = parseInt(c.value.replace(/[^\d]/g, ''), 10) || 0; saved.cart = cart; save(); plan(); };
      const vu = el('span', 'rt-unit'), cu = el('span', 'rt-unit');
      vu.append(v, el('small', 'muted', '神聖石')); cu.append(c, el('small', 'muted', '貢禮'));
      const del = el('button', 'cx-del', '✕', () => { cart.splice(i, 1); changed(); }); del.setAttribute('aria-label', '移除');
      r.append(name, cu, vu, tag, del); box.append(r);
    });
    $('rtCart').replaceChildren(box);
  }
  function plan() {
    saved.cart = cart; save();
    const d = decide(W, cart), box = el('div', 'ex-res');
    document.querySelectorAll('.rt-tag').forEach(t => { const [text, cls] = VERDICT[d.verdict[t.dataset.i]]; t.textContent = text; t.className = 'ex-v rt-tag ' + cls; });
    const steps = el('ol', 'ex-order'), li = (pic, ...parts) => { const l = el('li'); l.append(ico(pic), ...parts); steps.append(l); };
    const b = (...parts) => { const e = el('b'); e.append(...parts); return e; };
    const names = k => cart.filter((x, i) => d.verdict[i] === k).map(x => x.n || '這個');
    if (!W.t) { $('rtPlan').replaceChildren(el('p', 'note', '先填現在有多少貢禮。')); return; }
    if (names('defer').length) li('omen-of-chance', b(tm('先推遲', '推遲'), `：${names('defer').join('、')}`), el('span', 'muted', '付完把剩下的貢禮重新填上'));
    if (names('buy').length) li('altar-done', el('b', '', `買：${names('buy').join('、')}`), el('span', 'muted', `花 ${d.spent.toLocaleString()}，約 ${money(d.value)}`));
    if (d.reroll) li('n-reroll', b(tm('重骰')), el('span', 'muted', `重骰後剩 ${d.after.toLocaleString()}`));
    else {
      li('audience', b('剩下的全部', tm('上貢')), el('span', 'muted', RT.keys.audience ? `覲見國王今天 ${money(RT.keys.audience)}` : '累積覲見國王'));
    }
    const why = W.r > 0 && !d.reroll ? `重骰後會低於保留的 ${W.k.toLocaleString()}，不重骰。` : W.r > 0 ? '' : '沒有重骰了，這是最後一頁。';
    box.append(el('span', 'ex-v ' + (d.reroll ? 'go' : 'ok'), d.reroll ? '重骰' : '收尾上貢'), steps);
    if (why) box.append(el('p', 'note', why));
    if (cart.some((x, i) => x.t && d.verdict[i] !== 'skip' && d.verdict[i] !== 'ask')) box.append(el('p', 'note', '標「成交少」的價格不可靠，先到市集確認。'));
    $('rtPlan').replaceChildren(box);
  }
  function changed() { saved.cart = cart; save(); chips(); cartUI(); plan(); }

  window.ritual = { build, atLeast, decide, order };   // 給測試用
  nodes(); mods(); altarUI(); wallet(); changed();
  show(panes.some(p => p.dataset.p === saved.step) ? saved.step : panes[0].dataset.p);   // 預設第一個分頁
})();
