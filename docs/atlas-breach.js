// 裂痕決策工具：踩到裂痕 → 進到巢穴 → 回創生之樹 → 做戒指打王 → 開圖之前 → 點天賦。資料（BR）由 atlas_breach.py 產生。
(() => {
  const $ = id => document.getElementById(id);
  function el(tag, cls, text, on) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (on) e.onclick = on;
    return e;
  }
  const src = name => `icons/${/^(waystone|tablet0)$/.test(name) ? 'waystone' : 'breach/' + name}.webp`;
  function ico(name, cls) {
    const i = el('img', 'br-i' + (cls ? ' ' + cls : ''));
    i.src = src(name); i.alt = ''; i.loading = 'lazy';
    return i;
  }
  const KEY = 'poe2-breach';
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
  function seg(box, items, get, set) {                 // 一排單選按鈕；items: [[值, 文字, 圖示]]
    const draw = () => box.replaceChildren(...items.map(([v, text, pic]) => {
      const b = el('button', v === get() ? 'on' : '', text, () => { set(v); draw(); });
      if (pic) b.prepend(ico(pic));
      b.setAttribute('aria-pressed', v === get());
      return b;
    }));
    draw(); return draw;
  }
  function stepper(box, get, set, min, max, step = 1, label = '') {
    const num = el('input'); num.type = 'text'; num.inputMode = 'numeric'; num.value = get(); if (label) num.setAttribute('aria-label', label);
    const put = v => { v = Math.min(max, Math.max(min, v)); num.value = v; set(v); };
    num.onchange = () => put(parseFloat(num.value) || min);
    box.replaceChildren(el('button', '', '−', () => put(get() - step)), num, el('button', '', '＋', () => put(get() + step)));
  }
  const fmt = v => v == null ? '—' : v >= 1 ? `${+v.toFixed(2)} 神聖石` : `${+(v * BR.xd).toFixed(v * BR.xd < 10 ? 1 : 0)} 崇高石`;

  // ── 分頁 ──
  const panes = [...document.querySelectorAll('.br-pane')], tabs = [...document.querySelectorAll('.br-steps button')];
  function show(s) {
    panes.forEach(p => { p.hidden = p.dataset.p !== s; });
    tabs.forEach(b => { b.classList.toggle('on', b.dataset.s === s); b.setAttribute('aria-selected', b.dataset.s === s); });
    saved.tab = s; save();
    if (s === 'open') open2(); if (s === 'gen') genesis();
    markTerms(panes.find(p => p.dataset.p === s));
  }
  tabs.forEach(b => { b.onclick = () => show(b.dataset.s); });
  // 專有名詞：每個分頁裡第一次出現時加上虛線，點一下或滑過看一句說明
  const TERM = new RegExp(Object.keys(BR.terms).sort((a, b) => b.length - a.length).join('|'));
  function markTerms(root) {
    if (!root) return;
    const used = new Set([...root.querySelectorAll('.tm')].map(e => e.textContent));
    const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: n => n.parentElement.closest('.tm,button,select,code,svg,label,input') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
    const nodes = []; while (walk.nextNode()) nodes.push(walk.currentNode);
    nodes.forEach(n => {
      for (let m; (m = TERM.exec(n.data));) {
        const rest = n.splitText(m.index + m[0].length);
        if (!used.has(m[0])) {
          used.add(m[0]);
          const hit = n.splitText(m.index), t = el('span', 'tm', m[0]);
          t.tabIndex = 0; t.dataset.tip = BR.terms[m[0]]; t.onclick = e => e.stopPropagation(); hit.replaceWith(t);
        }
        n = rest;
      }
    });
  }

  // ── ① 天賦 ──
  const node = Object.fromEntries(BR.tree.map(n => [n.id, n])), parent = {}, kids = {};
  const adj = {};                                      // 資料裡的連線沒有固定方向，先變成雙向再從起點往外走
  BR.tree.forEach(n => n.c.forEach(c => { (adj[n.id] = adj[n.id] || []).push(c); (adj[c] = adj[c] || []).push(n.id); }));
  (function walk(id) { adj[id].forEach(c => { if (c === parent[id] || c === BR.start) return; parent[c] = id; (kids[id] = kids[id] || []).push(c); walk(c); }); })(BR.start);
  // 樹是從起點往外分岔的（每個節點只有一條路回起點），所以「點某個節點」＝把沿路都點起來
  const pathTo = id => { const p = []; for (let k = id; k !== BR.start; k = parent[k]) p.push(k); return p; };
  const below = id => [id, ...(kids[id] || []).flatMap(below)];
  function preset(goal, budget) {                      // 照目標的順序，在點數內能拿幾個拿幾個
    const got = new Set();
    for (const id of BR.goals[goal].o) {
      const need = pathTo(id).filter(k => !got.has(k));
      if (got.size + need.length <= budget) need.forEach(k => got.add(k));
    }
    return got;
  }
  let goal = saved.goal ?? 0, budget = saved.budget ?? 10;
  let alloc = new Set(saved.alloc || preset(goal, budget));
  const choice = Object.assign({}, BR.goals[goal].v, saved.choice || {});
  const has = name => [...alloc].some(k => node[k].n === name);
  const keep = () => { saved.alloc = [...alloc]; saved.choice = choice; saved.goal = goal; saved.budget = budget; save(); };
  function tree() {
    const NS = 'http://www.w3.org/2000/svg', s = (t, a) => { const e = document.createElementNS(NS, t); Object.entries(a).forEach(([k, v]) => e.setAttribute(k, v)); return e; };
    const svg = s('svg', { viewBox: '-80 -80 1830 1730', role: 'group', 'aria-label': '裂痕輿圖天賦樹' });
    BR.tree.forEach(n => n.c.forEach(c => svg.append(s('line', { x1: n.x, y1: n.y, x2: node[c].x, y2: node[c].y, class: alloc.has(c) ? 'on' : '' }))));
    BR.tree.forEach(n => {
      const big = n.s.length && !/數量$/.test(n.n), r = n.id === BR.start ? 46 : big ? 62 : 36;
      const on = n.id === BR.start || alloc.has(n.id);
      const g = s('g', { class: 'br-node' + (on ? ' on' : '') + (n.req ? ' lock' : ''), tabindex: n.id === BR.start ? -1 : 0, role: 'button', 'aria-pressed': on });
      const t = document.createElementNS(NS, 'title'); t.textContent = [n.n, ...n.s, n.req].filter(Boolean).join('\n');
      g.append(t, s('circle', { cx: n.x, cy: n.y, r }), s('image', { href: src(n.i), x: n.x - r * .8, y: n.y - r * .8, width: r * 1.6, height: r * 1.6 }));
      if (n.id !== BR.start) {
        const flip = () => { alloc.has(n.id) ? below(n.id).forEach(k => alloc.delete(k)) : pathTo(n.id).forEach(k => alloc.add(k)); tree(); };
        g.onclick = flip; g.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); flip(); } };
      }
      svg.append(g);
    });
    $('brTree').replaceChildren(svg);
    const used = alloc.size;
    $('brPts').textContent = `已用 ${used} / ${budget}`; $('brPts').className = 'br-pts' + (used > budget ? ' over' : '');
    const cnt = name => [...alloc].filter(k => node[k].n === name).length;
    const kv = (label, value) => { const d = el('div'); d.append(el('small', '', label), el('b', '', value)); return d; };
    $('brSum').replaceChildren(kv('胎贈數量', `+${cnt('胎贈數量') * 5}%`), kv('巢裔之血數量', `+${cnt('巢裔之血數量') * 5}%`),
      kv('通貨母胎點數', `${8 + (has('多樣控制') ? 2 : 0) + (has('增長財富') ? 5 : 0)}`));
    const picks = BR.tree.filter(n => alloc.has(n.id) && !/數量$/.test(n.n));
    $('brPicks').replaceChildren(...picks.map(n => {
      const li = el('li'), d = el('div');
      d.append(el('b', '', n.n));
      n.s.forEach(x => d.append(el('small', '', x)));
      if (n.req) d.append(el('small', 'br-req', n.req));
      if (n.v.length) {
        const box = el('div', 'ex-seg');
        seg(box, n.v.map((x, i) => [i, x]), () => choice[n.id] ?? 0, v => { choice[n.id] = v; keep(); });
        d.append(box);
      }
      li.append(ico(n.i, 'lg'), d);
      return li;
    }));
    if (!picks.length) $('brPicks').append(el('li', 'muted', '點樹上的節點，沿路會一起點起來；再點一次取消。'));
    keep();
  }
  seg($('brGoal'), BR.goals.map((g, i) => [i, g.n, g.i]), () => goal, v => {
    goal = v; Object.assign(choice, BR.goals[v].v); alloc = preset(goal, budget); delete saved.picks; tree();
  });
  stepper($('brBudget'), () => budget, v => { budget = v; alloc = preset(goal, budget); tree(); }, 2, BR.max, 2, '我有幾點裂痕天賦');
  $('brClear').onclick = () => { alloc = new Set(); tree(); };

  // ── ② 開圖：換界石與碑牌的搜尋字串 ──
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
  function build(kind, on, all) {                 // on: {詞綴名: 門檻或 true}
    const want = [], avoid = [];
    BR.mods[kind].forEach(([name, pat, , digits, bad]) => {
      if (!(name in on)) return;
      (bad ? avoid : want).push(pat.replace('{n}', () => atLeast(on[name], digits)));
    });
    const parts = avoid.length ? [`"!${avoid.join('|')}"`] : [];
    if (kind === 'tab' && parts.length + want.length) parts.unshift('"裂痕"');  // 通用詞綴每種碑牌都有，先限定種類
    if (want.length) parts.push(...(all ? want.map(w => `"${w}"`) : [`"${want.join('|')}"`]));
    return parts.join(' ');
  }
  const defaults = kind => {
    const on = {};
    (kind === 'ws' ? BR.ws : BR.goals[goal].tb).forEach(n => { const m = BR.mods[kind].find(x => x[0] === n); if (m) on[n] = m[2] ?? true; });
    return { on, all: false };
  };
  function modCard(kind, title, pic) {
    const picks = saved.picks = saved.picks || {};
    const st = picks[kind] = picks[kind] || defaults(kind), card = el('div', 'card ex-mod');
    const out = el('code', 'ex-out'), len = el('span', 'muted'), allBtn = el('button', 'cp');
    const refresh = () => {
      const rx = build(kind, st.on, st.all);
      out.textContent = rx || '先勾選詞綴';
      len.textContent = rx ? `${rx.length} 字` : ''; len.className = rx.length > 50 ? 'down' : 'muted';
      if (rx.length > 50) len.textContent += '，太長，少選一個';
      const wants = BR.mods[kind].filter(m => !m[4] && m[0] in st.on).length;
      allBtn.hidden = wants < 2; allBtn.textContent = st.all ? '全部都有才亮' : '有任一個就亮';
      save();
    };
    allBtn.onclick = () => { st.all = !st.all; refresh(); };
    const rows = BR.mods[kind].map(([name, , def, digits, bad, hint]) => {
      const r = el('div', 'ex-mrow' + (bad ? ' bad' : '')), box = el('input'), lab = el('label');
      box.type = 'checkbox'; box.checked = name in st.on;
      lab.append(box, el('span', '', (bad ? '避開 ' : '') + name)); r.append(lab);
      if (hint) r.append(el('small', 'muted', hint));
      if (def != null) {
        const top = 10 ** digits - 1, step = def >= 10 ? 5 : 1, wrap = el('span', 'cx-num');
        stepper(wrap, () => +st.on[name] || def, v => { st.on[name] = v; box.checked = true; refresh(); }, 1, top, step, `${name} 至少多少`);
        r.append(wrap, el('small', 'muted', '以上'));
        box.onchange = () => { box.checked ? st.on[name] = +wrap.querySelector('input').value || def : delete st.on[name]; refresh(); };
      } else box.onchange = () => { box.checked ? st.on[name] = true : delete st.on[name]; refresh(); };
      return r;
    });
    const act = el('div', 'cx-act');
    act.append(el('button', 'cx-main', '複製', () => { const rx = build(kind, st.on, st.all); if (rx) copy(rx); }), allBtn, len,
      el('button', 'cx-link', '還原預設', () => { delete picks[kind]; open2(); }));
    const h = el('h3', '', title); h.prepend(ico(pic, 'lg'));
    card.append(h, ...rows, out, act);
    refresh();
    return card;
  }
  let wsMods = saved.wsMods ?? 6;
  const riskPct = n => 5 * n;                      // 風險時刻：每條固定詞綴 +5%
  function open2() {
    const risk = $('brRisk');
    if (has('風險時刻')) {
      const card = el('div', 'card'), h = el('h3', '', '風險時刻'), row = el('div', 'br-row'), wrap = el('span', 'cx-num'), res = el('b', 'br-big');
      h.prepend(ico('n1', 'lg'));
      const draw = () => { res.textContent = `胎贈高一級 +${riskPct(wsMods)}%`; };
      stepper(wrap, () => wsMods, v => { wsMods = v; saved.wsMods = v; save(); draw(); }, 0, 8, 1, '換界石有幾條詞綴');
      row.append(el('span', 'muted', '換界石詞綴數'), wrap, res); draw();
      card.append(h, row); risk.replaceChildren(card);
    } else risk.replaceChildren();
    $('brMods').replaceChildren(modCard('ws', '換界石', 'waystone'), modCard('tab', '裂痕碑牌', 'tablet'));
    const tips = [['tablet', '每張裂痕碑牌加 1 個不穩定裂痕。'], ['waystone', '6 條詞綴的換界石可放 3 張碑牌（指南）。'],
      ['n-blood', '怪物群、稀有度只加地面掉落，不加巢裔之血（指南）。'], ['hand', '挑開闊的地圖；圈碰到牆的部分不生怪。']];
    $('brOpenTips').className = 'tips ex-tips';
    $('brOpenTips').replaceChildren(...tips.map(([i, t]) => { const li = el('li'); li.append(ico(i), el('span', '', t)); return li; }));
  }

  // ── ③ 圖內 ──
  let hp = 'ok';
  const offered = new Set();
  const RANK = { ok: ['loot', 'dmg', 'safe', 'hard'], low: ['safe', 'dmg', 'loot', 'hard'] };
  const KIND = { safe: '保命', dmg: '清怪', loot: '加獎勵', hard: '只變難' };
  function flameOrder(names, state) {              // 火焰的啟動順序；艾里絲血少時不碰會扣她血的
    const list = BR.skills.filter(s => names.includes(s[0]));
    const risky = s => /犧牲/.test(s[0]);
    const use = list.filter(s => s[2] !== 'hard' && !(state === 'low' && risky(s))).sort((a, b) => RANK[state].indexOf(a[2]) - RANK[state].indexOf(b[2]));
    return { use, skip: list.filter(s => !use.includes(s)) };
  }
  function flow(mode) {
    const done = new Set();
    $(mode === 'hive' ? 'brFlowH' : 'brFlowU').replaceChildren(...BR.flow[mode].map(([i, t, d, tag], k) => {
      const li = el('li'), box = el('div'), b = el('b', '', t);
      if (tag === 'new') b.append(el('span', 'br-tag new', '1.0 新'));
      box.append(b); if (d) box.append(el('small', '', d));
      li.append(ico(i), box);
      li.onclick = () => { done.has(k) ? done.delete(k) : done.add(k); li.classList.toggle('done', done.has(k)); };
      return li;
    }));
    const hive = $('brHive');
    if (mode !== 'hive') return;
    const grid = el('div', 'br-skills'), res = el('div'), row = el('div', 'br-row'), hpBox = el('div', 'ex-seg');
    const verdict = () => {
      if (!offered.size) return res.replaceChildren();
      const { use, skip } = flameOrder([...offered], hp), box = el('div', 'br-res'), ol = el('ol');
      use.forEach(s => { const li = el('li'); li.append(ico(s[1]), el('b', '', s[0]), el('span', 'br-tag', KIND[s[2]])); if (s[3]) li.append(el('small', 'muted', ' ' + s[3])); ol.append(li); });
      box.append(el('p', 'note', '照這個順序啟動：'), ol);
      if (skip.length) { const p = el('p', 'note', '不要點：'); skip.forEach(s => p.append(ico(s[1]), el('span', 'br-tag no', s[0]))); box.append(p); }
      res.replaceChildren(box);
    };
    seg(hpBox, [['ok', '艾里絲血多'], ['low', '艾里絲血少']], () => hp, v => { hp = v; verdict(); });
    row.append(el('span', 'muted', '現在'), hpBox, el('button', 'cx-link', '清除', () => { offered.clear(); flow('hive'); }));
    BR.skills.forEach(s => {
      const b = el('button', `br-skill k-${s[2]}` + (offered.has(s[0]) ? ' sel' : ''), null, () => {
        offered.has(s[0]) ? offered.delete(s[0]) : offered.add(s[0]); b.classList.toggle('sel'); b.setAttribute('aria-pressed', offered.has(s[0])); verdict();
      });
      b.append(ico(s[1]), el('span', '', s[0])); b.setAttribute('aria-pressed', offered.has(s[0]));
      grid.append(b);
    });
    const h = el('h2', 'br-sub', '場上出現哪些火焰？'); h.prepend(ico('s-EnhancedAura', 'lg'));
    hive.replaceChildren(h, row, grid, res); verdict();
  }

  // ── ④ 創生之樹 ──
  // 每個排除節點只能擇一：排掉該組最便宜的。假設每種催化劑機率相同，算每顆催化劑的平均價值。
  function catPlan(groups) {
    const priced = groups.flatMap(g => g.items).filter(x => x.div > 0);
    const mean = a => a.length ? a.reduce((s, x) => s + x.div, 0) / a.length : null;
    const cut = groups.map(g => { const p = g.items.filter(x => x.div > 0); return p.length > 1 ? p.reduce((a, b) => b.div < a.div ? b : a) : null; });
    const kept = priced.filter(x => !cut.includes(x));
    return { before: mean(priced), after: mean(kept), cut, n: priced.length };
  }
  const splinterPlan = (sp, stone, n) => sp && stone ? { sell: sp * n, make: stone, best: stone > sp * n ? 'make' : 'sell', diff: Math.abs(stone - sp * n) } : null;
  let haveSp = saved.haveSp ?? BR.splinters;
  function genesis() {
    const box = $('brGen'), plan = catPlan(BR.cats);
    const fruits = el('div', 'br-fruits');
    BR.fruits.forEach(([n, i, grows, womb]) => { const d = el('div', 'br-fruit'), t = el('div'); t.append(el('b', '', n), el('small', '', `${womb} → ${grows}`)); d.append(ico(i, 'xl'), t); fruits.append(d); });
    const h1 = el('h2', 'br-sub', '胎贈放哪裡'); h1.prepend(ico('tree', 'lg'));
    const h2 = el('h2', 'br-sub', '通貨母胎：今天排除哪種催化劑'); h2.prepend(ico('n-cur', 'lg'));
    const cats = el('div', 'br-cats');
    BR.cats.forEach((g, gi) => {
      const card = el('div', 'card br-cat'), ul = el('ul'), top = Math.max(...g.items.map(x => x.div || 0));
      card.append(el('h3', '', g.node));
      [...g.items].sort((a, b) => (b.div || 0) - (a.div || 0)).forEach(x => {
        const li = el('li', x === plan.cut[gi] ? 'cut' : x.div && x.div === top ? 'top' : '');
        li.append(ico('c-' + x.i), el('span', '', x.tw || x.en), el('b', '', x.txt || '無價格'));
        if (x === plan.cut[gi]) li.append(el('span', 'br-tag no', '排除'));
        ul.append(li);
      });
      card.append(ul); cats.append(card);
    });
    const kv = el('div', 'br-kv'), cell = (label, value, cls) => { const d = el('div'); d.append(el('small', '', label), el('b', cls || '', value)); return d; };
    if (plan.n) kv.append(cell('每顆催化劑平均（不排除）', fmt(plan.before)), cell('排除 3 種後', fmt(plan.after), 'br-big'),
      cell('多賺', plan.before ? `+${Math.round((plan.after / plan.before - 1) * 100)}%` : '—'));
    const pts = 8 + (has('多樣控制') ? 2 : 0) + (has('增長財富') ? 5 : 0);
    const tips = el('ul', 'tips ex-tips');
    [['n-cur', `三個排除節點共 8 點；再走到「提煉完成」（只產催化劑）共 12 點。你的通貨母胎有 ${pts} 點。`],
      ['j-attack', '珠寶用的精製催化劑：催化劑有 4%（強化造物 10%）機率變成珠寶催化劑。'],
      ['n-small', '期望值假設每種催化劑機率相同，實際權重未公開。']].forEach(([i, t]) => { const li = el('li'); li.append(ico(i), el('span', '', t)); tips.append(li); });
    // 斷片：賣掉還是合成裂痕石
    const h3 = el('h2', 'br-sub', '裂痕斷片：賣還是合成'); h3.prepend(ico('splinter', 'lg'));
    const sp = BR.px.splinter, st = BR.px.stone, spBox = el('div', 'card'), row = el('div', 'br-row'), wrap = el('span', 'cx-num'), out = el('div');
    const drawSp = () => {
      const p = splinterPlan(sp && sp.div, st && st.div, BR.splinters), stones = Math.floor(haveSp / BR.splinters);
      if (!p) return out.replaceChildren(el('p', 'note', '今天沒有斷片或裂痕石的價格。'));
      const v = el('div', 'ex-v ' + (p.best === 'make' ? 'go' : 'ok'), p.best === 'make' ? '合成裂痕石' : '直接賣斷片');
      const k = el('div', 'br-kv');
      k.append(cell(`${BR.splinters} 個斷片直接賣`, fmt(p.sell)), cell('1 顆裂痕石', fmt(p.make)), cell(`你的 ${haveSp} 個可做`, `${stones} 顆`),
        cell('合成比直接賣', `${p.best === 'make' ? '+' : '−'}${fmt(p.diff * Math.max(1, stones))}`));
      out.replaceChildren(v, k, el('p', 'note', `${BR.splinters} 個斷片 → 啟示之胎贈 → 裂痕石母胎。生育要花巢裔之血，數量未確認，沒算進去。`));
    };
    stepper(wrap, () => haveSp, v => { haveSp = v; saved.haveSp = v; save(); drawSp(); }, 0, 30000, 100, '我有幾個裂痕斷片');
    row.append(ico('splinter'), el('span', 'muted', '我有'), wrap, el('span', 'muted', '個'));
    spBox.append(row, out); drawSp();
    box.replaceChildren(h1, fruits, h2, cats, kv, tips, h3, spBox);
  }

  // ── ⑤ 品質與頭目 ──
  // 可達品質＝基底上限（＋裂痕精髓 20），硬上限 50；waste 是被上限吃掉的部分
  function qPlan(base, ess, cur, per) {
    const raw = base + (ess ? BR.essQ : 0), max = Math.min(BR.cap, raw), need = Math.max(0, max - cur);
    return { max, waste: raw - max, need, count: per > 0 ? Math.ceil(need / per) : null };
  }
  const Q = Object.assign({ base: 1, ess: false, cur: 0, per: 1, cat: 'Reaver Catalyst' }, saved.q || {});
  function quality() {
    const box = $('brQual'), all = BR.cats.flatMap(g => g.items);
    const h = el('h2', 'br-sub', '戒指、項鍊品質要幾顆催化劑'); h.prepend(ico('ring', 'lg'));
    const card = el('div', 'card'), out = el('div');
    const r1 = el('div', 'br-row'), b = el('div', 'ex-seg'), r2 = el('div', 'br-row'), r3 = el('div', 'br-row'), r4 = el('div', 'br-row');
    const draw = () => {
      saved.q = Q; save();
      const base = BR.bases[Q.base][1], p = qPlan(base, Q.ess, Q.cur, Q.per), c = all.find(x => x.en === Q.cat) || {};
      const bar = el('div', 'br-q'), part = (cls, w) => { const i = el('i', cls); i.style.width = w * 2 + '%'; return i; };
      bar.append(part('a', Math.min(Q.cur, p.max)), part('b', p.need), part('d', p.waste));
      const k = el('div', 'br-kv'), cell = (label, value, cls) => { const d = el('div'); d.append(el('small', '', label), el('b', cls || '', value)); return d; };
      k.append(cell('可達品質', `${p.max}%`, 'br-big'), cell('還要', `${p.need}%`), cell('催化劑', p.count == null ? '—' : `${p.count} 顆`),
        cell('今天花費', p.count != null && c.div ? fmt(p.count * c.div) : '無價格'));
      out.replaceChildren(bar, k);
      if (p.waste) out.append(el('p', 'note down', `超過上限 ${BR.cap}%，浪費 ${p.waste}%：${BR.bases[Q.base][0]}不要再用裂痕精髓。`));
    };
    seg(b, BR.bases.map((x, i) => [i, `${x[0]} ${x[1]}%`]), () => Q.base, v => { Q.base = v; draw(); });
    r1.append(el('span', 'muted', '基底'), b);
    const ess = el('label', 'ex-chk'), eb = el('input'); eb.type = 'checkbox'; eb.checked = Q.ess; eb.onchange = () => { Q.ess = eb.checked; draw(); };
    ess.append(eb, ico('essence'), el('span', '', `裂痕精髓 +${BR.essQ}% 最大品質`), el('span', 'br-tag new', '1.0 改'));
    r2.append(ess);
    const w1 = el('span', 'cx-num'), w2 = el('span', 'cx-num');
    stepper(w1, () => Q.cur, v => { Q.cur = v; draw(); }, 0, BR.cap, 5, '現在品質');
    stepper(w2, () => Q.per, v => { Q.per = v; draw(); }, 1, 20, 1, '每顆催化劑加多少品質');
    r3.append(el('span', 'muted', '現在品質'), w1, el('span', 'muted', '每顆 +'), w2, el('span', 'br-tag q', '每顆加多少未確認，看遊戲內提示'));
    const sel = el('select'); sel.setAttribute('aria-label', '用哪種催化劑');
    all.forEach(x => { const o = el('option', '', `${x.tw || x.en}${x.txt ? '｜' + x.txt : ''}`); o.value = x.en; sel.append(o); });
    sel.value = Q.cat; sel.onchange = () => { Q.cat = sel.value; draw(); };
    r4.append(el('span', 'muted', '催化劑'), sel);
    card.append(r1, r2, r3, r4, out); draw();
    box.replaceChildren(h, card);

    const bossBox = $('brBoss'), h2 = el('h2', 'br-sub', '頭目：賣門票還是自己打'); h2.prepend(ico('boss', 'lg'));
    const px = BR.px, list = el('ul', 'br-picks');
    const line = (pic, title, sub, items) => {
      const li = el('li'), d = el('div'); d.append(el('b', '', title), el('small', '', sub));
      items.filter(Boolean).forEach(([name, p]) => { const s = el('small'); s.append(el('span', '', name + '　'), el('b', '', p ? p.txt : '無價格')); d.append(s); });
      li.append(ico(pic, 'lg'), d); return li;
    };
    const weak = [px.aftermath, px.inevit].every(p => !p || p.div < .05);
    list.append(
      line('boss', '烈許的統領．弗倫', '穩定後稀有怪殺光有機率出現', [['弗倫的餘波', px.aftermath], ['弗倫的必然', px.inevit]]),
      line('n8', '昔日之托沃＋昔日之艾許', '裂痕據點中心；必掉裂痕領主囊腫', [['裂痕領主囊腫', px.sac], ['裂痕領主的裂隙', px.rift], ['裂痕領主的融合', px.amalgam]]),
      line('sac', '萬眾歸一．烈許', '拿裂痕領主囊腫找修道院的幻夢者；每殺給 3 點天賦（1.0 由 6 改 3）', [['門票：裂痕領主囊腫', px.sac], ['烈許的寶庫鑰匙', px.key]]));
    const tips = el('ul', 'tips ex-tips');
    const tip = (i, t) => { const li = el('li'); li.append(ico(i), el('span', '', t)); tips.append(li); };
    if (weak && (px.aftermath || px.inevit)) tip('n-rare', '弗倫的兩顆寶石今天幾乎不值錢：枷鎖研習不用點。');
    if (px.sac) tip('sac', `不打烈許：囊腫直接賣 ${px.sac.txt}，穩拿。沒有公開掉率，算不出打一場的期望值。`);
    tip('stone', '裂痕石用來揭露輿圖上的裂痕據點；據點裡每張圖都有巢穴。');
    bossBox.replaceChildren(h2, list, tips);
  }

  window.breach = { atLeast, build, pathTo, below, preset, catPlan, splinterPlan, qPlan, flameOrder, riskPct };   // 給測試用
  tree(); flow('unstable'); flow('hive'); quality();
  show(tabs.some(b => b.dataset.s === saved.tab) ? saved.tab : tabs[0].dataset.s);
})();
