// 深淵玩法頁的互動。資料在 atlas_abyss.py 產生的 AB。
(() => {
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text, on) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (on) e.addEventListener('click', on);
    return e;
  };
  const ico = (name, cls = 'ex-i') => { const i = el('img', cls); i.src = `icons/abyss/${name}.webp`; i.alt = ''; i.loading = 'lazy'; return i; };
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem('ab') || '{}') || {}; } catch { saved = {}; }
  const save = () => { try { localStorage.setItem('ab', JSON.stringify(saved)); } catch { /* 無痕模式 */ } };
  const tm = (name, text) => { const s = el('span', 'tm', text || name); s.tabIndex = 0; s.dataset.tip = AB.tip[name]; return s; };
  const P = AB.p, price = en => P[en] ? P[en].t : '';
  const money = d => d >= 1 ? `${d.toFixed(1)} 神聖石` : `${(d * AB.xd).toFixed(d * AB.xd >= 10 ? 0 : 1)} 崇高石`;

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
  function seg(box, opts, get, set) {
    box.replaceChildren(...opts.map(([v, label, ic]) => {
      const b = el('button', get() === v ? 'on' : '', null, () => { set(v); seg(box, opts, get, set); });
      if (ic) b.append(ico(ic));
      b.append(label); b.setAttribute('aria-pressed', get() === v);
      return b;
    }));
  }
  function stepper(box, get, set, min, max, step = 1) {
    const inp = el('input'); inp.type = 'number'; inp.min = min; inp.max = max; inp.value = get(); inp.setAttribute('aria-label', '數值');
    const put = v => { v = Math.max(min, Math.min(max, Math.round(+v) || 0)); inp.value = v; set(v); };
    inp.addEventListener('change', () => put(inp.value));
    box.replaceChildren(el('button', '', '−', () => put(+inp.value - step)), inp, el('button', '', '+', () => put(+inp.value + step)));
    box.querySelectorAll('button').forEach(b => { b.type = 'button'; });
  }

  // ── 步驟切換 ──
  function show(s) {
    document.querySelectorAll('.ab-steps button').forEach(b => { b.classList.toggle('on', b.dataset.s === s); b.setAttribute('aria-selected', b.dataset.s === s); });
    document.querySelectorAll('.ab-pane').forEach(p => { p.hidden = p.dataset.p !== s; });
    saved.tab = s; save();
  }
  document.querySelectorAll('.ab-steps button').forEach(b => { b.setAttribute('role', 'tab'); b.addEventListener('click', () => show(b.dataset.s)); });

  // ── ① 天賦 ──
  let goal = saved.goal || 'bone';
  const took = saved.took || {};               // {節點名: true 或 選項}
  let small = saved.small || 0;
  function factions() {
    const rows = AB.fac.map(f => {
      const bone = f.bone && P[`Ancient ${f.bone}`], om = P[f.omen];
      return { f, bone, om, v: bone ? bone.d : 0 };
    });
    const best = rows.filter(r => r.v).sort((a, b) => b.v - a.v)[0];
    const box = el('div', 'ab-box');
    const h = el('div', 'ab-row');
    const ft = el('b'); ft.append(tm('力量平衡'), '選哪個', tm('勢力'));
    h.append(ico('t-AbyssNotable1', 'ex-i lg'), ft);
    if (best) h.append(el('b', 'ab-verdict', `今天：${best.f.n}`));
    box.append(h);
    rows.forEach(r => {
      const d = el('div', 'ab-fac' + (r === best ? ' best' : ''));
      d.append(el('b', '', r.f.n), el('span', '', r.f.chest));
      const s = el('span', 'ab-grow');
      if (r.f.bone) { s.append(ico(`${AB.bones.find(b => b.en === r.f.bone).i}-a`), r.bone ? `${r.bone.tw} ${r.bone.t}` : '骨頭'); } else s.append('不出骨頭');
      d.append(s);
      const o = el('span', 'muted'); o.append(ico(AB.ico[r.f.omen]), `${AB.omenTw[r.f.omen]}${r.om ? ' ' + r.om.t : ''}`);
      d.append(o); box.append(d);
    });
    box.append(el('p', 'note', '寶箱種類要點「詭譎嫌忌」才會照勢力分。'));
    $('abFac').replaceChildren(box);
  }
  function points() {
    const n = Object.keys(took).length + small;
    $('abPts').textContent = `已點 ${n} / 35`;
    saved.took = took; saved.small = small; save();
  }
  function tree() {
    const rec = n => n.goals.includes(goal);
    const list = [...AB.tree].sort((a, b) => rec(b) - rec(a));
    const sm = el('div', 'ab-node' + (AB.small.goals.includes(goal) ? ' rec' : ''));
    const smHead = el('div', 'ab-nh'); smHead.append(ico(AB.small.ico, 'ex-i lg'), el('b', '', `${AB.small.name} ×${AB.small.n}`));
    const smNum = el('div', 'cx-num'), smOut = el('span', 'ab-grow', '');
    const smText = () => { smOut.textContent = `每點 +${AB.small.each}%，現在 +${small * AB.small.each}%`; };
    stepper(smNum, () => small, v => { small = v; smText(); points(); }, 0, AB.small.n); smText();
    const smRow = el('div', 'ab-row'); smRow.append(smNum, smOut); sm.append(smHead, smRow);
    $('abTree').replaceChildren(sm, ...list.map(n => {
      const d = el('div', 'ab-node' + (rec(n) ? ' rec' : '') + (took[n.n] ? ' on' : ''));
      const lab = el('label', 'ab-nh'), cb = el('input'); cb.type = 'checkbox'; cb.checked = !!took[n.n];
      cb.addEventListener('change', () => { if (cb.checked) took[n.n] = took[n.n] || true; else delete took[n.n]; points(); tree(); });
      lab.append(cb, ico(n.i, 'ex-i lg'), el('b', '', n.n));
      if (n.g) lab.append(el('span', 'ab-gate', n.g === 'N' ? '北側' : '南側'));
      if (rec(n)) lab.append(el('span', 'ab-rec', '建議'));
      d.append(lab);
      const ul = el('ul', 'ab-nt'); n.t.forEach(t => ul.append(el('li', '', t))); d.append(ul);
      if (n.opt.length) {
        const s = el('div', 'ex-seg');
        seg(s, n.opt.map(o => [o, o]), () => took[n.n], v => { took[n.n] = v; cb.checked = true; d.classList.add('on'); points(); });
        d.append(s);
      }
      return d;
    }));
    points();
  }
  seg($('abGoal'), AB.goals.map(g => [g.k, g.n, g.i]), () => goal, v => { goal = v; saved.goal = v; save(); tree(); });

  // ── ② 換界石與碑牌：搜尋字串 ──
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
  function build(kind, on, all) {                // on：{詞綴名: 門檻或 true}
    const want = [], avoid = [];
    AB.mods[kind].forEach(([name, pat, , digits, bad]) => {
      if (!(name in on)) return;
      (bad ? avoid : want).push(pat.replace('{n}', () => atLeast(on[name], digits)));
    });
    const parts = avoid.length ? [`"!${avoid.join('|')}"`] : [];
    if (want.length) parts.push(...(all ? want.map(w => `"${w}"`) : [`"${want.join('|')}"`]));
    return parts.join(' ');
  }
  const slots = n => n < 1 ? 0 : n <= 2 ? 1 : n <= 5 ? 2 : 3;
  const picks = saved.picks || {};
  function state(kind) {
    if (!picks[kind]) {
      const on = {};
      AB.on[kind].forEach(n => { const m = AB.mods[kind].find(x => x[0] === n); if (m) on[n] = m[2] ?? true; });
      picks[kind] = { on, all: false };
    }
    return picks[kind];
  }
  function modCard(kind, title, icon) {
    const st = state(kind), card = el('div', 'card ab-mod');
    const h = el('h3'); h.append(ico(icon), title); card.append(h);
    const out = el('code', 'ex-out'), len = el('span', 'muted');
    const refresh = () => {
      const rx = build(kind, st.on, st.all);
      out.textContent = rx || '（先勾選詞綴）';
      len.textContent = `${rx.length} / 50 字`; len.className = rx.length > 50 ? 'down' : 'muted';
      saved.picks = picks; save();
    };
    AB.mods[kind].forEach(([name, , def, digits, bad, hint]) => {
      const row = el('div', 'ex-mrow' + (bad ? ' bad' : '')), lab = el('label'), cb = el('input');
      cb.type = 'checkbox'; cb.checked = name in st.on;
      lab.append(cb, el('span', '', (bad ? '避開 ' : '') + name)); row.append(lab);
      if (hint) row.append(el('small', 'muted', hint));
      if (def != null) {
        const num = el('div', 'cx-num');
        stepper(num, () => (typeof st.on[name] === 'number' ? st.on[name] : def), v => { if (name in st.on) { st.on[name] = v; refresh(); } }, 1, 10 ** digits - 1);
        row.append(num);
        cb.addEventListener('change', () => { if (cb.checked) st.on[name] = +num.querySelector('input').value; else delete st.on[name]; refresh(); });
      } else cb.addEventListener('change', () => { if (cb.checked) st.on[name] = true; else delete st.on[name]; refresh(); });
      card.append(row);
    });
    const allBtn = el('button', 'cx-chip' + (st.all ? ' sel' : ''), '全部都要符合', () => { st.all = !st.all; allBtn.classList.toggle('sel', st.all); allBtn.setAttribute('aria-pressed', st.all); refresh(); });
    allBtn.setAttribute('aria-pressed', st.all);
    const act = el('div', 'cx-act');
    act.append(el('button', 'cx-main', '複製', () => { const rx = build(kind, st.on, st.all); if (rx) copy(rx); }), allBtn, len);
    card.append(out, act); refresh();
    return card;
  }
  let wsN = saved.wsN ?? 6;
  function slotText() {
    const s = slots(wsN);
    $('abSlots').textContent = s ? `可放 ${s} 塊碑牌` : '不能放碑牌';
  }
  function mods() {
    stepper($('abWsN'), () => wsN, v => { wsN = v; saved.wsN = v; save(); slotText(); }, 0, 8); slotText();
    $('abMods').replaceChildren(modCard('tab', '深淵碑牌', 'tablet'), modCard('ws', '換界石', 'hub'));
  }

  // ── ③ 怪物詞綴 ──
  let mm = saved.mm || '', fog = 'in';
  const omenLine = en => { const s = el('span', 'ab-om'); s.append(ico(AB.ico[en]), AB.omenTw[en] + (price(en) ? ` ${price(en)}` : '')); return s; };
  function mmOut() {
    const m = AB.mm.find(x => x.n === mm);
    if (!m) return $('abMmOut').replaceChildren();
    const box = el('div', 'ab-box'), h = el('div', 'ab-row');
    const kind = el('span', 'ab-kind ' + m.k); kind.append(tm(m.k === 'l' ? '巫妖詞綴' : '深淵詞綴'));
    h.append(el('b', 'ab-mmn', m.n), kind);
    if (m.en) h.append(el('small', 'muted', m.en));
    box.append(h, el('p', '', m.d));
    if (m.do) { const p = el('p', 'ab-do'); p.append(el('b', '', '→ '), m.do); box.append(p); }
    if (m.loot.length) {
      const own = m.loot.find(x => x.startsWith('Omen'));
      const drops = el('div', 'ab-drops');
      if (m.en === "Amanamu's Void") {
        const s = el('div', 'ex-seg');
        seg(s, [['in', '在霧內殺'], ['out', '在霧外殺']], () => fog, v => { fog = v; mmOut(); });
        box.append(s);
        (fog === 'in' ? [own] : AB.any).forEach(en => drops.append(omenLine(en)));
      } else {
        [own, ...AB.any].forEach(en => drops.append(omenLine(en)));
        m.loot.filter(x => !x.startsWith('Omen') && x !== '*').forEach(x => drops.append(el('span', 'ab-om', x)));
      }
      box.append(el('small', 'muted', '有機率多掉 1 個：'), drops);
    }
    $('abMmOut').replaceChildren(box);
  }
  function monsters() {
    $('abMm').replaceChildren(...AB.mm.map(m => {
      const b = el('button', 'cx-chip' + (m.k === 'l' ? ' ab-lich' : '') + (mm === m.n ? ' sel' : ''), m.n, () => { mm = mm === m.n ? '' : m.n; saved.mm = mm; save(); monsters(); });
      b.setAttribute('aria-pressed', mm === m.n);
      return b;
    }));
    mmOut();
  }

  // ── ④ 無盡深淵 ──
  let lvl = saved.lvl ?? 80;
  function lootRow(x) {
    const p = P[x.en], d = el('div', 'ab-loot');
    const name = el('span', 'ab-grow'); if (x.i) name.append(ico(x.i));
    name.append(el('b', '', p ? p.tw : (AB.omenTw[x.en] || x.en)));
    if (x.src) name.append(el('small', 'muted', x.src));
    d.append(name, el('b', 'ab-pr', p ? p.t : '-'));
    if (p && p.c != null) d.append(el('small', p.c > 0 ? 'up' : p.c < 0 ? 'down' : 'muted', `${p.c > 0 ? '+' : ''}${Math.round(p.c)}%`));
    return d;
  }
  const byPrice = list => [...list].sort((a, b) => (P[b.en]?.d || 0) - (P[a.en]?.d || 0));
  function depth() {
    const end = AB.loot.filter(x => x.src.includes('終點大寶庫')), box = el('div', 'ab-box');
    const h = el('div', 'ab-row'); h.append(el('span', 'ex-v go', '進'), el('b', '', '終點大寶庫才掉這些'));
    box.append(h, ...byPrice(end).map(x => lootRow({ ...x, src: '' })));
    const rules = el('ul', 'ab-rules');
    [['m-well', '怪物等級＝地圖 +1。'], ['m-pit', '在裡面死掉會回到入口，而且不能再進去。'],
      ['m-crack', '稀有怪都帶 1 條深淵詞綴；終點那隻同時帶巫妖詞綴和深淵詞綴，殺掉才能開寶箱。'],
      ['o-light', '裡面的稀有怪不用巫妖詞綴也會掉光明之兆。'], ['m-chest', '開完大寶庫，畫面左側有按鈕直接回地表。']]
      .forEach(([i, t]) => { const li = el('li'); li.append(ico(i), t); rules.append(li); });
    const boss = el('div', 'ab-box'), bh = el('div', 'ab-row'), num = el('div', 'cx-num'), v = el('b', 'ab-verdict');
    const bossText = () => { v.textContent = lvl >= 78 ? '可能有頭目（要點深淵之怒，25%）' : '不會有頭目'; v.classList.toggle('down', lvl < 78); };
    stepper(num, () => lvl, x => { lvl = x; saved.lvl = x; save(); bossText(); }, 65, 85); bossText();
    bh.append(ico('invite', 'ex-i lg'), el('span', '', '區域等級'), num, v);
    const inv = P["Kulemak's Invitation"], bl = el('ul', 'ab-rules');
    [['invite', `頭目：光芒吞噬者．塔仕古爾、黑血奴役者．凡德羅斯，掉骷髏馬克的邀請${inv ? `（今天 ${inv.t}）` : ''}。`],
      ['m-well', '邀請拿到靈魂之井跳下去，打骷髏馬克的容器；不打就直接賣。'],
      ['t-AbyssNotable2', '培育之后．伊古蘿葛：深淵開在地圖頭目旁邊才會出現。']]
      .forEach(([i, t]) => { const li = el('li'); li.append(ico(i), t); bl.append(li); });
    boss.append(bh, bl);
    $('abDepth').replaceChildren(box, rules, boss);
  }

  // ── ⑤ 掉落 ──
  function bones() {
    const all = AB.bones.flatMap(b => AB.tiers.map(t => P[`${t.en} ${b.en}`]?.d || 0)), top = Math.max(0, ...all);
    const g = el('div', 'ab-bones');
    g.append(el('span'), ...AB.tiers.map(t => { const s = el('span', 'ab-th'), tb = el('b'); tb.append(t.en === 'Ancient' ? tm('古老') : t.n); s.append(tb); if (t.lim) s.append(el('small', 'muted', t.lim)); return s; }));
    AB.bones.forEach(b => {
      const h = el('span', 'ab-bh'); h.append(el('b', '', b.n), el('small', 'muted', b.use)); g.append(h);
      AB.tiers.forEach(t => {
        const p = P[`${t.en} ${b.en}`], c = el('span', 'ab-cell' + (p && top && p.d === top ? ' best' : ''));
        c.append(ico(`${b.i}-${t.i}`, 'ex-i lg'), el('b', '', p ? p.t : '-')); g.append(c);
      });
    });
    $('abBones').replaceChildren(g);
    $('abLoot').replaceChildren(...byPrice(AB.loot).map(lootRow));
  }
  function hit(pool, want, echo) {               // 一次給 3 個不重複選項、等權重；echo＝重骰一次
    if (pool < 3 || want < 1) return 0;
    let miss = 1;
    for (let i = 0; i < 3; i++) miss *= pool - want - i > 0 ? (pool - want - i) / (pool - i) : 0;
    const p = 1 - miss;
    return echo ? 1 - (1 - p) ** 2 : p;
  }
  const hs = saved.hit || { pool: 12, want: 1, echo: false, bone: 'Ancient Jawbone', light: false };
  function hitBox() {
    const box = $('abHit'), row = (label, node) => { const r = el('div', 'ab-row'), l = el('span', 'ab-grow'); l.append(...[].concat(label)); r.append(l, node); return r; };
    const out = el('div', 'ab-hit'), a = el('div', 'cx-num'), b = el('div', 'cx-num');
    const sel = el('select'); sel.setAttribute('aria-label', '骨頭');
    AB.tiers.forEach(t => AB.bones.forEach(bn => { const o = el('option', '', `${t.n}的${bn.n}${price(`${t.en} ${bn.en}`) ? '　' + price(`${t.en} ${bn.en}`) : ''}`); o.value = `${t.en} ${bn.en}`; sel.append(o); }));
    sel.value = hs.bone;
    const chk = (label, key, icon) => { const l = el('label', 'ex-chk'), c = el('input'); c.type = 'checkbox'; c.checked = hs[key]; c.addEventListener('change', () => { hs[key] = c.checked; calc(); }); l.append(c, ico(icon), label); return l; };
    const calc = () => {
      const p = hit(hs.pool, hs.want, hs.echo), n = p ? 1 / p : 0;
      const bone = P[hs.bone]?.d, echo = P['Omen of Abyssal Echoes']?.d, light = P['Omen of Light']?.d;
      out.replaceChildren(el('b', 'ab-big', `${(p * 100).toFixed(0)}%`), el('span', '', p ? `平均 ${n.toFixed(1)} 根` : '候選至少要 3 個'));
      if (p && bone != null && (!hs.echo || echo != null) && (!hs.light || light != null)) {
        const cost = n * (bone + (hs.echo ? echo : 0)) + (hs.light ? (n - 1) * light : 0);
        out.append(el('b', 'ab-pr', `約 ${money(cost)}`));
      }
      saved.hit = hs; save();
    };
    stepper(a, () => hs.pool, v => { hs.pool = v; calc(); }, 3, 60);
    stepper(b, () => hs.want, v => { hs.want = v; calc(); }, 1, 20);
    sel.addEventListener('change', () => { hs.bone = sel.value; calc(); });
    box.replaceChildren(row('骨頭', sel), row(['這個部位的', tm('褻瀆詞綴'), '有幾種'], a), row('其中幾種你能接受', b),
      chk(`用深淵迴響之兆重骰一次${price('Omen of Abyssal Echoes') ? '（' + price('Omen of Abyssal Echoes') + '）' : ''}`, 'echo', 'o-echo'),
      chk(`沒中就用光明之兆＋無效石洗掉再來${price('Omen of Light') ? '（' + price('Omen of Light') + '，無效石另計）' : ''}`, 'light', 'o-light'), out,
      el('p', 'note', '假設每種詞綴機率一樣。褻瀆過的物品不能再褻瀆，沒中要先洗掉或換一件。'));
    calc();
  }

  window.abyss = { atLeast, build, slots, hit };   // 給測試用
  factions(); tree(); mods(); monsters(); depth(); bones(); hitBox();
  show(saved.tab || document.querySelector('.ab-steps button').dataset.s);   // 預設第一個分頁
})();
