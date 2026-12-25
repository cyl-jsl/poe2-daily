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
  window.war = { neighbours, targets, frontline, usable, bestQuest };
  if (!$('wrFac')) return;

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

  bars(); map(); list(); quest(); marks();
  const sp = WR.silas.p; $('wrSilas').textContent = sp ? `今天 ${sp.t}。` : '';
  go(saved.step || 1);
})();
