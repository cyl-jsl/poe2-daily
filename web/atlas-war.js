// 城堡（國戰）頁的互動。資料在 atlas_war.py 產生的 WR。
(() => {
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text, on) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (on) e.addEventListener('click', on);
    return e;
  };
  const ico = (name, cls = 'ex-i') => { const i = el('img', cls); i.src = `icons/league/${name}.webp`; i.alt = ''; i.loading = 'lazy'; return i; };
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem('wr') || '{}') || {}; } catch { saved = {}; }
  try { saved.fac = localStorage.getItem('leagueFac') || saved.fac || ''; } catch { /* 無痕模式 */ }
  const save = () => {
    try { localStorage.setItem('wr', JSON.stringify(saved)); localStorage.setItem('leagueFac', saved.fac || ''); } catch { /* 無痕模式 */ }
  };

  // ── 純計算（測試會用）；城堡 c = [x, y, 陣營, 相對強度, 指揮官數, 相鄰, 有武器, 佔領日] ──
  function neighbours(cs) {                              // 相鄰關係補成雙向
    const adj = cs.map(() => new Set());
    cs.forEach((c, i) => c[5].forEach(j => { if (cs[j]) { adj[i].add(j); adj[j].add(i); } }));
    return adj;
  }
  // 打得到的敵方城堡：和我方任何一座相鄰；弱的排前面，同強度先打駐守指揮官少的
  function targets(cs, fac) {
    const adj = neighbours(cs);
    return cs.map((c, i) => ({ i, c, from: [...adj[i]].filter(j => cs[j][2] === fac) }))
      .filter(t => t.c[2] !== fac && t.from.length).sort((a, b) => a.c[3] - b.c[3] || a.c[4] - b.c[4]);
  }
  // 我方的前線城堡：和敵方相鄰；弱的排前面（最需要協防）
  function frontline(cs, fac) {
    const adj = neighbours(cs);
    return cs.map((c, i) => ({ i, c, foes: [...adj[i]].filter(j => cs[j][2] !== fac) }))
      .filter(t => t.c[2] === fac && t.foes.length).sort((a, b) => a.c[3] - b.c[3] || a.c[4] - b.c[4]);
  }
  // 這個部位、這個物品等級能用哪些重鑄通貨
  function usable(slot, ilvl) {
    return WR.marks.filter(m => m.s.includes(slot)).map(m => ({ m, ok: m.max == null || ilvl <= m.max }));
  }
  const bestQuest = qs => qs.filter(q => q.p).sort((a, b) => b.p.d - a.p.d)[0] || null;
  const range = (a, first) => a === 9 ? '9' : a === 0 || (first && a === 1) ? '\\d' : `[${a}-9]`;
  const any = k => k > 2 ? `\\d{${k}}` : '\\d'.repeat(k);
  function atLeast(n, digits) {                           // 與探險頁同一套寫法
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
  // 換界石／碑牌搜尋字串。tier：{dir:'ge'|'le', n}；le＝排除 n+1 以上，再用「階級」限定是換界石。or：想要的詞綴任一條符合就算
  function loBuild(mods, on, tier, or) {
    const want = [], avoid = [];
    mods.forEach(([name, pat, , digits, bad]) => {
      if (!(name in on)) return;
      (bad ? avoid : want).push(pat.replace('{n}', () => atLeast(on[name], digits)));
    });
    if (tier && tier.dir === 'le') { if (tier.n < 16) avoid.push(`階級 ${atLeast(tier.n + 1, 2)}`); want.unshift('階級'); }
    else if (tier) want.unshift(`階級 ${atLeast(tier.n, 2)}`);
    const parts = avoid.length ? [`"!${avoid.join('|')}"`] : [];
    if (want.length) parts.push(...(or ? [`"${want.join('|')}"`] : want.map(w => `"${w}"`)));
    return parts.join(' ');
  }
  window.war = { neighbours, targets, frontline, usable, bestQuest, atLeast, loBuild };
  if (!$('wrFac')) return;

  function toast(text, ms = 2000) {
    const t = $('cxToast'); t.textContent = text; t.classList.add('on');
    clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove('on'), ms);
  }
  async function copy(rx) {
    let ok = false;
    const ta = el('textarea', 'cx-tmp'); ta.value = rx; document.body.append(ta); ta.select();
    try { ok = document.execCommand('copy'); } catch { /* 改用新的方式 */ }
    ta.remove();
    if (!ok) try { await navigator.clipboard.writeText(rx); ok = true; } catch { /* 兩種都被擋 */ }
    toast(ok ? '已複製，到倉庫按 Ctrl+F 貼上' : `複製被擋，請手動選取：${rx}`, ok ? 2000 : 12000);
  }
  function stepper(box, get, set, min, max) {
    box.textContent = '';
    const inp = el('input'); inp.type = 'number'; inp.value = get(); inp.min = min; inp.max = max; inp.setAttribute('aria-label', '數量');
    const put = v => { v = Math.max(min, Math.min(max, Math.round(+v) || min)); inp.value = v; set(v); };
    inp.addEventListener('change', () => put(inp.value));
    box.append(el('button', '', '−', () => put(get() - 1)), inp, el('button', '', '+', () => put(get() + 1)));
  }
  const COL = { E: '#5aa9e6', M: '#f0b445', K: '#ef7a6c', '': '#8e8a80' };
  const facName = k => WR.fac[k] || '無人';
  function seg(box, opts, get, set) {
    box.textContent = '';
    opts.forEach(([k, t]) => { const b = el('button', get() === k ? 'on' : '', t, () => { set(k); seg(box, opts, get, set); }); b.setAttribute('aria-pressed', get() === k); box.append(b); });
  }
  const tabs = [...document.querySelectorAll('.wr-steps button')], panes = [...document.querySelectorAll('.wr-pane')];
  function go(s) {
    saved.step = s; save();
    tabs.forEach(b => { const on = b.dataset.s === String(s); b.classList.toggle('on', on); b.setAttribute('aria-selected', on); });
    panes.forEach(p => { p.hidden = p.dataset.p !== String(s); });
  }
  tabs.forEach(b => { b.setAttribute('role', 'tab'); b.addEventListener('click', () => go(b.dataset.s)); });

  // ── ① 戰況 ──
  const live = WR.live;
  function bars() {
    const box = $('wrBars'); box.textContent = '';
    if (!live) { box.append(el('p', 'note', '這次產生網頁時抓不到官方城堡資料。到輿圖左上的面板看自己陣營的稀有度。')); return; }
    const total = live.c.length || 1, top = Math.max(...Object.values(live.n));
    Object.keys(WR.fac).forEach(k => {
      const r = el('div', 'wr-bar' + (saved.fac === k ? ' me' : ''));
      const fill = el('i'); fill.style.width = `${live.n[k] / total * 100}%`; fill.style.background = COL[k];
      const t = el('span', 'wr-bt'); t.append(el('b', '', facName(k)), el('span', '', ` ${live.n[k]} 座｜稀有度 +${live.n[k]}%｜駐守指揮官 ${live.cmd[k].toLocaleString('en-US')}`));
      if (live.n[k] === top) t.append(el('span', 'wr-tag', '領先'));
      r.append(fill, t); box.append(r);
    });
    $('wrTime').textContent = live.t ? `資料時間 ${live.t.replace('T', ' ').replace('Z', ' UTC')}` : '';
  }
  function row(t, extra) {
    const c = t.c, r = el('button', 'wr-t' + (saved.pick === t.i ? ' on' : ''), null, () => { saved.pick = saved.pick === t.i ? null : t.i; save(); map(); list(); });
    const dot = el('i', 'wr-dot'); dot.style.background = COL[c[2]];
    const m = el('span', 'wr-grow'); m.append(el('b', '', `(${c[0]}, ${c[1]}) ${facName(c[2])}`), el('small', 'muted', ` ${extra}`));
    r.append(dot, m, el('span', 'wr-str', `強度 ${c[3].toFixed(2)}`), el('small', 'muted', `指揮官 ${c[4]}`));
    if (c[6]) r.append(el('span', 'wr-tag warn', '有武器'));
    return r;
  }
  function list() {
    const box = $('wrTargets'); box.textContent = '';
    if (!live) return;
    if (!saved.fac) { box.append(el('p', 'note', '選一個陣營，就列出現在打得到的城堡。')); return; }
    const ts = targets(live.c, saved.fac), fr = frontline(live.c, saved.fac);
    box.append(el('h3', 'wr-h3', `打得到的城堡（${ts.length}）先打弱的`));
    if (!ts.length) box.append(el('p', 'note', '沒有和我方相鄰的敵方城堡。'));
    ts.slice(0, saved.more ? 99 : 6).forEach(t => box.append(row(t, `鄰接我方 ${t.from.length} 座｜${c8(t.c)}`)));
    if (ts.length > 6) box.append(el('button', 'cx-link', saved.more ? '只看前 6 座' : `全部 ${ts.length} 座`, () => { saved.more = !saved.more; save(); list(); }));
    box.append(el('h3', 'wr-h3', `我方最危險的前線（${fr.length}）`));
    fr.slice(0, 4).forEach(t => box.append(row(t, `被 ${t.foes.length} 座敵方包圍｜${c8(t.c)}`)));
    box.append(el('p', 'note', '強度是官方資料的相對值（0–1），算法未公開。座標是輿圖格子，(0, 0) 是原點。'));
  }
  const c8 = c => c[7] ? `${c[7].slice(5)} 佔領` : '';
  function map() {
    const box = $('wrMap'); box.textContent = '';
    if (!live || !live.c.length) return;
    const NS = 'http://www.w3.org/2000/svg', cs = live.c, xs = cs.map(c => c[0]), ys = cs.map(c => c[1]);
    const x0 = Math.min(...xs, 0) - 1.5, x1 = Math.max(...xs, 0) + 1.5, y0 = Math.min(...ys, 0) - 1.5, y1 = Math.max(...ys, 0) + 1.5;
    const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('viewBox', `${x0} ${-y1} ${x1 - x0} ${y1 - y0}`); svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', '城堡分布圖');
    const mk = (tag, at) => { const n = document.createElementNS(NS, tag); Object.entries(at).forEach(([k, v]) => n.setAttribute(k, v)); return n; };
    const adj = neighbours(cs), hot = new Set(saved.fac ? targets(cs, saved.fac).map(t => t.i) : []);
    adj.forEach((s, i) => s.forEach(j => { if (j > i) svg.append(mk('line', { x1: cs[i][0], y1: -cs[i][1], x2: cs[j][0], y2: -cs[j][1], class: cs[i][2] === cs[j][2] ? 'wr-l' : 'wr-l x' })); }));
    svg.append(mk('path', { d: 'M-.5 0H.5M0-.5V.5', class: 'wr-o' }));
    cs.forEach((c, i) => {
      const n = mk('circle', { cx: c[0], cy: -c[1], r: saved.pick === i ? .75 : c[2] === saved.fac ? .5 : .42, fill: COL[c[2]], class: 'wr-c' + (hot.has(i) ? ' hot' : '') + (saved.pick === i ? ' on' : '') });
      const tip = document.createElementNS(NS, 'title'); tip.textContent = `(${c[0]}, ${c[1]}) ${facName(c[2])}｜強度 ${c[3].toFixed(2)}｜指揮官 ${c[4]}`; n.append(tip);
      n.addEventListener('click', () => { saved.pick = saved.pick === i ? null : i; save(); map(); list(); info(i); });
      svg.append(n);
    });
    const lg = el('div', 'wr-lg');
    Object.keys(WR.fac).forEach(k => { const d = el('i', 'wr-dot'); d.style.background = COL[k]; lg.append(d, el('span', '', facName(k))); });
    lg.append(el('span', 'muted', '白圈＝打得到'));
    box.append(svg, lg, el('div', 'wr-info', ''));
    if (saved.pick != null && cs[saved.pick]) info(saved.pick);
  }
  function info(i) {
    const box = document.querySelector('.wr-info'), c = live.c[i]; if (!box) return;
    box.textContent = saved.pick === i ? `(${c[0]}, ${c[1]}) ${facName(c[2])}｜強度 ${c[3].toFixed(2)}｜駐守指揮官 ${c[4]}｜${c8(c)}${c[6] ? '｜有武器' : ''}` : '';
  }
  seg($('wrFac'), Object.keys(WR.fac).map(k => [k, WR.fac[k]]), () => saved.fac, v => { saved.fac = v; saved.pick = null; save(); bars(); map(); list(); });

  // ── ② 軍閥與圖印 ──
  function quest() {
    const box = $('wrQuest'), best = bestQuest(WR.quest); box.textContent = '';
    WR.quest.forEach(q => {
      const c = el('div', 'wr-card' + (q === best ? ' best' : ''));
      const h = el('div', 'wr-ch'); h.append(el('b', '', q.n)); if (q === best) h.append(el('span', 'wr-tag', '今天最值錢'));
      const s = el('div', 'wr-loot'); s.append(ico(q.si, 'ex-i lg'), el('span', 'wr-grow', q.sig), el('b', 'wr-pr', q.p ? q.p.t : '沒有行情'));
      if (q.p && q.p.c != null) s.append(el('small', q.p.c > 0 ? 'up' : q.p.c < 0 ? 'down' : 'muted', `${q.p.c > 0 ? '+' : ''}${Math.round(q.p.c)}%`));
      const v = el('div', 'wr-loot'); v.append(ico(q.vi, 'ex-i lg'), el('span', 'wr-grow', q.vial), el('small', 'muted', `鮮血標記：${q.slot}`));
      c.append(h, el('small', 'muted', q.boss), s, v); box.append(c);
    });
    const sv = $('wrSevira'); sv.textContent = '';
    sv.append(el('b', '', '塞拉斯之主．瑟薇拉'), el('small', 'muted', '　鮮血聖所，區域等級 80；門票是三枚圖印各一'));
    sv.append(el('p', '', WR.sevira ? `打一次等於放棄 ${WR.sevira} 的圖印。掉落率沒有公開；沒把握就直接賣圖印。` : '圖印今天沒有完整行情，算不出門票成本。'));
  }

  // ── ③ 重鑄通貨 ──
  function marks() {
    saved.slot = saved.slot || 'w'; saved.ilvl = saved.ilvl || 82;
    seg($('wrSlot'), WR.slots, () => saved.slot, v => { saved.slot = v; save(); marks(); });
    const n = $('wrIlvl'); n.textContent = '';
    const inp = el('input'); inp.type = 'number'; inp.min = 1; inp.max = 100; inp.value = saved.ilvl; inp.setAttribute('aria-label', '物品等級');
    const put = v => { saved.ilvl = Math.max(1, Math.min(100, Math.round(+v) || 1)); save(); marks(); };
    inp.addEventListener('change', () => put(inp.value));
    n.append(el('button', '', '−', () => put(saved.ilvl - 1)), inp, el('button', '', '+', () => put(saved.ilvl + 1)));
    const box = $('wrMarks'), us = usable(saved.slot, saved.ilvl); box.textContent = '';
    const priced = WR.marks.some(m => m.p);
    $('wrIlvlNote').textContent = us.some(u => !u.ok) ? '物品等級太高，灰色的不能用' : '';
    us.sort((a, b) => b.ok - a.ok).forEach(({ m, ok }) => {
      const k = WR.kinds[m.k], r = el('div', 'wr-m' + (ok ? '' : ' no'));
      const t = el('div', 'wr-grow'); t.append(el('b', '', m.n), el('span', `wr-tag k${m.k}`, k.n), el('small', 'wr-e', ok ? k.d : `物品等級 ${m.max} 以下才能用`));
      r.append(ico(m.i, 'wr-mi'), t); if (priced) r.append(el('b', 'wr-pr', m.p ? m.p.t : '沒有行情')); box.append(r);
    });
    if (!priced && us.length) box.append(el('p', 'note', '今天的行情資料沒有收錄重鑄通貨，價格要到交易所看。'));
    if (!us.length) box.append(el('p', 'note', '這個部位沒有對應的重鑄通貨。'));
  }

  // ── 換界石與碑牌怎麼配（最後堡壘頁與城堡頁同一份寫法） ──
  function loadout(LO, pfx) {
    const st = saved.lo = saved.lo || {}, body = $(pfx + 'LoBody');
    const pick = (mods, names) => { const o = {}; names.forEach(n => { const [k, v] = [].concat(n), m = mods.find(x => x[0] === k); if (m) o[k] = v ?? m[2] ?? true; }); return o; };
    const state = i => st[i] || (st[i] = { tier: LO.scenes[i].tier, ws: pick(LO.ws, LO.scenes[i].ws), tab: pick(LO.tab, LO.scenes[i].tab) });
    const img = name => { const i = el('img', 'ex-i'); i.src = `icons/${name}.webp`; i.alt = ''; return i; };
    function card(title, icon, mods, on, rx, top) {
      const c = el('div', pfx + '-lo-c'), h = el('h3'); h.append(img(icon), title); c.append(h);
      const out = el('code', 'ex-out'), len = el('span', 'muted');
      const refresh = () => {
        const s = rx(); out.textContent = s || '（先勾選詞綴）';
        len.textContent = `${s.length} / 50 字`; len.className = s.length > 50 ? pfx + '-over' : 'muted'; save();
      };
      if (top) c.append(top(refresh));
      mods.forEach(([name, , def, digits, bad, hint]) => {
        const row = el('div', 'ex-mrow' + (bad ? ' bad' : '')), lab = el('label'), cb = el('input');
        cb.type = 'checkbox'; cb.checked = name in on;
        lab.append(cb, el('span', '', (bad ? '避開 ' : '') + name)); row.append(lab);
        if (hint) row.append(el('small', 'muted', hint));
        if (def != null) {
          const num = el('div', 'cx-num');
          stepper(num, () => (typeof on[name] === 'number' ? on[name] : def), v => { if (name in on) { on[name] = v; refresh(); } }, 1, 10 ** digits - 1);
          row.append(num);
          cb.addEventListener('change', () => { if (cb.checked) on[name] = +num.querySelector('input').value; else delete on[name]; refresh(); });
        } else cb.addEventListener('change', () => { if (cb.checked) on[name] = true; else delete on[name]; refresh(); });
        c.append(row);
      });
      const act = el('div', 'cx-act');
      act.append(el('button', 'cx-main', '複製', () => { const s = rx(); if (s) copy(s); }), len);
      c.append(out, act); refresh();
      return c;
    }
    function draw() {
      const i = Math.min(saved.loScene || 0, LO.scenes.length - 1), s = LO.scenes[i], cur = state(i);
      seg($(pfx + 'LoScene'), LO.scenes.map((x, k) => [k, x.n]), () => Math.min(saved.loScene || 0, LO.scenes.length - 1), v => { saved.loScene = v; save(); draw(); });
      body.textContent = '';
      const g = el('div', pfx + '-lo-g');
      g.append(card('換界石', 'waystone', LO.ws, cur.ws, () => loBuild(LO.ws, cur.ws, { dir: s.dir, n: cur.tier }), refresh => {
        const row = el('div', 'ex-mrow'), num = el('div', 'cx-num');
        stepper(num, () => cur.tier, v => { cur.tier = v; refresh(); }, 1, 16);
        row.append(el('label', '', s.dir === 'le' ? '階級最高' : '階級最低'), num);
        return row;
      }));
      const slots = s.slots === 0 ? '不放' : s.slots ? `放 ${s.slots} 張` : '隨意';
      if (s.slots === 0) { const c = el('div', pfx + '-lo-c'), h = el('h3'); h.append(img('tablet'), '碑牌：不放'); c.append(h, el('p', 'note', '這個情境不用準備碑牌。')); g.append(c); }
      else {
        const c = card(`碑牌：${slots}`, 'tablet', LO.tab, cur.tab, () => loBuild(LO.tab, cur.tab, null, true));
        if (s.slots === 3) c.append(el('p', 'note', '換界石要有 6 條詞綴才有 3 個碑牌格；3–5 條 2 格，1–2 條 1 格。'));
        g.append(c);
      }
      const tips = el('ul', 'tips'); s.tips.forEach(t => tips.append(el('li', '', t)));
      body.append(el('p', pfx + '-lo-d', s.d), g, tips);
    }
    draw();
  }

  bars(); map(); list(); quest(); marks(); loadout(WR.lo, 'wr');
  const sp = WR.silas.p; $('wrSilas').textContent = sp ? `今天 ${sp.t}。` : '';
  go(1);
})();
