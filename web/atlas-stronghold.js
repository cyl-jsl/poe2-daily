// 最後堡壘頁的互動。資料在 atlas_stronghold.py 產生的 SH。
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
  const fmt = n => Math.round(n).toLocaleString('en-US');
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem('sh') || '{}') || {}; } catch { saved = {}; }
  const save = () => {
    try { localStorage.setItem('sh', JSON.stringify(saved)); localStorage.setItem('leagueFac', saved.fac || ''); } catch { /* 無痕模式 */ }
  };
  try { saved.fac = saved.fac || localStorage.getItem('leagueFac') || ''; } catch { /* 無痕模式 */ }

  // ── 純計算（測試會用） ──
  const LV = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
  const split = en => { const m = en.match(/^(.*) (I|II|III|IV|V)$/); return m ? [m[1], LV[m[2]]] : [en, 0]; };
  // 前置：同名建築的前一級要先蓋
  function ready(b, built) {
    const [base, lv] = split(b.en);
    if (lv < 2) return true;
    const prev = SH.b.find(x => x.f === b.f && split(x.en)[0] === base && split(x.en)[1] === lv - 1);
    return !prev || built.has(prev.en);
  }
  // 順序：便宜的新兵種 → 產速 → 昂貴的新兵種 → 升階與省花費；同一級先蓋便宜的
  const rank = b => b.k === 'U' ? (b.c > SH.pricey ? 2 : 0) : b.k === 'P' ? 1 : 3;
  function plan(fac, builtList) {
    const built = new Set(builtList), out = [];
    const left = SH.b.filter(b => b.f === fac && !built.has(b.en));
    while (left.length) {                                 // 每一步從「現在能蓋」的挑最優先的，蓋了才解鎖下一級
      const can = left.filter(b => ready(b, built)).sort((a, b) => rank(a) - rank(b) || a.c - b.c);
      if (!can.length) break;
      out.push(can[0]); built.add(can[0].en); left.splice(left.indexOf(can[0]), 1);
    }
    return out;
  }
  // 手上的補給照順序能連蓋幾棟；買不起的第一棟算還差多少
  function afford(order, supplies) {
    let rest = supplies; const now = [];
    for (const b of order) { if (b.c > rest) return { now, next: b, short: b.c - rest, rest }; rest -= b.c; now.push(b); }
    return { now, next: null, short: 0, rest };
  }
  const mult = r => r === 'v' ? SH.vet : r === 'e' ? SH.elite : 1;
  const unit = en => SH.u.find(u => u.en === en);
  const power = rows => rows.reduce((s, r) => s + (unit(r.en) ? unit(r.en).p * mult(r.r) * r.n : 0), 0);
  // 補到門檻最省金幣的堡壘兵種：只看自己陣營、直接招募（不是升階）、招募建築已蓋好的
  function cheapest(fac, short, built) {
    const c = SH.u.filter(u => u.f === fac && u.g && !u.tr && (!built || built.includes(u.b))).map(u => ({ u, n: Math.ceil(short / u.p) }))
      .map(x => ({ ...x, gold: x.n * x.u.g })).sort((a, b) => a.gold - b.gold);
    return c[0] || null;
  }
  const maps = (p, m) => m > 0 ? Math.floor(p / m) : 0;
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
  const tierRx = n => `"階級 ${atLeast(n, 2)}"`;
  window.stronghold = { plan, afford, power, cheapest, maps, atLeast, tierRx, ready, loBuild };
  if (!$('shFac')) return;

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
  const name = b => b.tw ? `${b.tw}` : b.en;
  // 英文兵種旁的中文說明：照資料表的類型標籤翻
  const TAG = { Human: '人類', Melee: '近戰', Ranged: '遠程', Lightweight: '輕型', Gargantuan: '巨型', Undead: '不死' };
  const tagTw = u => u.tag.split(' ').map(t => TAG[t] || t).reverse().join('・');
  const what = b => { const u = SH.u.find(x => x.b === b.en && x.f === b.f); return u ? `（${tagTw(u)}兵，戰力 ${u.p}）` : ''; };
  const kind = { U: '新兵種', P: '產速', T: '升階', C: '省花費' };
  const facName = k => (SH.fac.find(f => f.k === k) || {}).n || '';

  // ── 分頁 ──
  const tabs = [...document.querySelectorAll('.sh-steps button')], panes = [...document.querySelectorAll('.sh-pane')];
  function go(s) {
    saved.step = s; save();
    tabs.forEach(b => { const on = b.dataset.s === String(s); b.classList.toggle('on', on); b.setAttribute('aria-selected', on); });
    panes.forEach(p => { p.hidden = p.dataset.p !== String(s); });
  }
  tabs.forEach(b => { b.setAttribute('role', 'tab'); b.addEventListener('click', () => go(b.dataset.s)); });

  // ── ① 陣營 ──
  function factions() {
    const box = $('shFac'); box.textContent = '';
    const live = SH.fac.every(f => f.castles != null), top = live ? Math.max(...SH.fac.map(f => f.castles)) : -1;
    SH.fac.forEach(f => {
      const c = el('button', 'sh-fac' + (saved.fac === f.k ? ' on' : '') + (f.castles === top ? ' best' : ''), null, () => {
        saved.fac = f.k; save(); factions(); buildings(); army();
      });
      c.setAttribute('aria-pressed', saved.fac === f.k);
      const h = el('div', 'sh-fh'); h.append(el('b', '', f.n), el('small', 'muted', f.en));
      if (f.castles === top) h.append(el('span', 'sh-tag', '稀有度最高'));
      const big = el('div', 'sh-big', live ? `+${f.castles}%` : '—');
      big.append(el('small', 'muted', live ? ` 稀有度（${f.castles} 座城堡）` : ' 抓不到即時城堡數'));
      c.append(h, big, el('div', 'sh-fd', `${f.style}｜${f.d}`), el('div', 'muted sh-fd', `全建築 ${fmt(f.total)} 補給`));
      box.append(c);
    });
    $('shFacNote').textContent = (live && SH.t ? `城堡數資料時間 ${SH.t.replace('T', ' ').replace('Z', ' UTC')}，會變動。` : '')
      + (saved.fac ? `你的陣營：${facName(saved.fac)}。` : '點一個當作你的陣營，後面三步會照它算。');
  }

  // ── ② 建築 ──
  const builtOf = () => (saved.built = saved.built || {})[saved.fac] || (saved.built[saved.fac] = []);
  function bRow(b, extra) {
    const r = el('div', 'sh-b'); r.append(ico(b.i, 'sh-bi'));
    const m = el('div', 'sh-grow'); const t = el('b', '', name(b));
    if (b.tw) t.append(el('small', 'muted', ` ${b.en}`));
    m.append(t, el('small', 'sh-e', b.e + what(b))); r.append(m, el('span', `sh-k k${b.k}`, kind[b.k]), el('b', 'sh-c', b.c ? fmt(b.c) : '免費'));
    if (extra) r.append(extra);
    return r;
  }
  function buildings() {
    const next = $('shNext'), list = $('shList'); next.textContent = ''; list.textContent = '';
    if (!saved.fac) { next.append(el('p', 'note', '先到「第一次進據點」選陣營。')); $('shProg').textContent = ''; return; }
    const built = builtOf(), all = SH.b.filter(b => b.f === saved.fac), order = plan(saved.fac, built);
    const sup = Math.max(0, +saved.sup || 0), a = afford(order, sup), remain = order.reduce((s, b) => s + b.c, 0);
    $('shProg').textContent = `${built.length}／${all.length} 棟，全蓋完還要 ${fmt(remain)} 補給`;
    const box = el('div', 'sh-box');
    if (!order.length) box.append(el('p', 'sh-ok', '全部蓋完了。補給留給任務與協防。'));
    else {
      box.append(el('h3', 'sh-h3', a.now.length ? `現在蓋這 ${a.now.length} 棟（共 ${fmt(sup - a.rest)}，剩 ${fmt(a.rest)}）` : '下一棟'));
      a.now.forEach(b => box.append(bRow(b, el('button', 'cp', '蓋好了', () => { built.push(b.en); saved.sup = Math.max(0, (+saved.sup || 0) - b.c); $('shSup').value = saved.sup; save(); buildings(); }))));
      if (a.next) {
        const [lo, hi] = SH.perMap, n1 = Math.ceil(a.short / hi), n2 = Math.ceil(a.short / lo), n = n1 === n2 ? `${n1}` : `${n1}–${n2}`;
        box.append(bRow(a.next), el('p', 'sh-short', `還差 ${fmt(a.short)} 補給，約 ${n} 張階級 15 補給圖（玩家回報每張 ${fmt(lo)}–${fmt(hi)}）`));
      }
    }
    next.append(box);
    all.slice().sort((x, y) => x.en.localeCompare(y.en)).forEach(b => {
      const lab = el('label', 'sh-b sh-chk' + (built.includes(b.en) ? ' on' : '')), cb = el('input'); cb.type = 'checkbox'; cb.checked = built.includes(b.en);
      cb.addEventListener('change', () => { const i = built.indexOf(b.en); if (cb.checked && i < 0) built.push(b.en); if (!cb.checked && i >= 0) built.splice(i, 1); save(); buildings(); });
      const row = bRow(b); lab.append(cb, ...row.childNodes); list.append(lab);
    });
  }
  $('shSup').value = saved.sup || '';
  $('shSup').addEventListener('input', () => { saved.sup = +$('shSup').value || 0; save(); buildings(); });

  // ── ③ 出兵 ──
  function army() {
    const rows = saved.army = saved.army || [], sel = $('shAdd'), box = $('shArmy'); sel.textContent = ''; box.textContent = '';
    sel.append(new Option('＋ 加入部隊', ''));
    const pool = SH.u.filter(u => saved.all ? true : u.f === saved.fac);
    ['E', 'M', 'K', 'N', 'S'].forEach(f => {
      const us = pool.filter(u => u.f === f); if (!us.length) return;
      const g = el('optgroup'); g.label = facName(f) || (f === 'N' ? '無陣營（前哨）' : '桑古爾（前哨）');
      us.forEach(u => g.append(new Option(`${u.en}｜${tagTw(u)}｜戰力 ${u.p}`, u.en))); sel.append(g);
    });
    rows.forEach((r, i) => {
      const u = unit(r.en); if (!u) return;
      const row = el('div', 'sh-b'); if (u.i) row.append(ico(u.i, 'sh-bi'));
      const m = el('div', 'sh-grow'); m.append(el('b', '', u.en), el('small', 'sh-e', `${tagTw(u)}兵｜戰力 ${u.p}｜生命 ${fmt(u.life)}｜傷害 ${u.dmg}`));
      row.append(m);
      if (u.rk) {
        const sg = el('div', 'ex-seg');
        [['', '一般'], ['v', '老兵'], ['e', '精英']].forEach(([k, t]) => { const b = el('button', (r.r || '') === k ? 'on' : '', t, () => { r.r = k; save(); army(); }); sg.append(b); });
        row.append(sg);
      }
      const n = el('div', 'cx-num'); stepper(n, () => r.n, v => { r.n = v; save(); verdict(); }, 1, 9999);
      row.append(n, el('button', 'cx-link', '移除', () => { rows.splice(i, 1); save(); army(); })); box.append(row);
    });
    verdict();
  }
  function verdict() {
    const v = $('shVerdict'), rows = saved.army || [], need = +saved.need || 0, p = power(rows); v.textContent = '';
    v.append(el('div', 'sh-big', fmt(p)), el('small', 'muted', ' 目前軍隊戰力'));
    if (!need) { v.append(el('p', 'note', '填上任務要求的戰力，就告訴你還差多少。')); return; }
    if (p >= need) {
      const over = p - need;
      v.append(el('p', 'sh-ok', over ? `夠了，多 ${fmt(over)}。多的可以留在預備隊，少損失一點。` : '剛好過門檻。'));
    } else {
      const short = need - p, c = saved.fac && cheapest(saved.fac, short, builtOf());
      v.append(el('p', 'sh-short', `還差 ${fmt(short)} 戰力。`));
      if (c) v.append(el('p', '', `堡壘最省：${c.u.en} × ${fmt(c.n)}，資料表金幣 ${fmt(c.gold)}`));
      else if (saved.fac) v.append(el('p', 'muted', '堡壘招募：先到「手上有補給」勾選已經蓋好的建築。'));
      v.append(el('p', 'muted', `前哨招募：約 ${fmt(short * SH.opg)} 金幣（每點戰力 ${SH.opg}）`));
    }
  }
  $('shAdd').addEventListener('change', () => {
    const en = $('shAdd').value; if (!en) return;
    const rows = saved.army = saved.army || [], hit = rows.find(r => r.en === en && !r.r);
    if (hit) hit.n += 10; else rows.push({ en, n: 10, r: '' });
    save(); army();
  });
  $('shAll').checked = !!saved.all;
  $('shAll').addEventListener('change', () => { saved.all = $('shAll').checked; save(); army(); });
  $('shNeed').value = saved.need || '';
  $('shNeed').addEventListener('input', () => { saved.need = +$('shNeed').value || 0; save(); verdict(); });

  // ── ④ 指揮官 ──
  function cmd() {
    const p = +saved.cp || 0, m = +saved.cm || 0, v = $('shCmd'); v.textContent = '';
    if (!p || !m) { v.append(el('p', 'note', '兩格都填，就算出這批兵大約能跑幾張圖。')); return; }
    const n = maps(p, m);
    v.append(el('div', 'sh-big', `${n} 張`), el('small', 'muted', ' 之後要補兵'));
    v.append(el('p', n ? 'sh-ok' : 'sh-short', n ? `排 ${n} 張相連的圖就好；每張消耗約 ${fmt(m)} 戰力（玩家實測）。` : '兵力不到一張圖的戰力，先補兵。'));
  }
  [['shCp', 'cp'], ['shCm', 'cm']].forEach(([id, k]) => {
    $(id).value = saved[k] || ''; $(id).addEventListener('input', () => { saved[k] = +$(id).value || 0; save(); cmd(); });
  });

  function seg(box, opts, get, set) {
    box.textContent = '';
    opts.forEach(([k, t]) => { const b = el('button', get() === k ? 'on' : '', t, () => { set(k); seg(box, opts, get, set); }); b.setAttribute('aria-pressed', get() === k); box.append(b); });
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

  factions(); buildings(); army(); cmd(); loadout(SH.lo, 'sh'); go(1);
})();
