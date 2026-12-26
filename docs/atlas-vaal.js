// 阿茲里的神廟（瓦爾遺跡）玩法頁的互動。資料在 atlas_vaal.py 產生的 VA。
// 上半是不碰畫面的計算，node 也能載入來測。
const VA_CALC = (() => {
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
  function build(list, on, all) {                // list：詞綴表；on：{詞綴名: 門檻或 true}
    const want = [], avoid = [];
    list.forEach(([name, pat, , digits, bad]) => {
      if (!(name in on)) return;
      (bad ? avoid : want).push(pat.replace('{n}', () => atLeast(on[name], digits)));
    });
    const parts = avoid.length ? [`"!${avoid.join('|')}"`] : [];
    if (want.length) parts.push(...(all ? want.map(w => `"${w}"`) : [`"${want.join('|')}"`]));
    return parts.join(' ');
  }
  const slots = n => n < 1 ? 0 : n <= 2 ? 1 : n <= 5 ? 2 : 3;
  // 房間階級：相鄰條件最多到 3 階；聖徽再 +1；點了超凡進展上限才是 4
  function tier(base, weights, medal, t4, max = 4) {
    const top = Math.min(max, t4 ? 4 : 3);
    const nat = Math.min(max, 3, base + weights.reduce((a, b) => a + b, 0));
    return Math.min(top, nat + (medal ? 1 : 0));
  }
  // 同類房間第 4 間起遞減：第 k 間 ×0.9^(k-3)
  function stack(value, n) {
    let sum = 0;
    for (let k = 1; k <= n; k++) sum += value * (k <= 3 ? 1 : 0.9 ** (k - 3));
    return sum;
  }
  function crystals(have, extraPct = 0) {
    have = Math.max(0, Math.min(60, have));
    const need = 6 - have % 6;
    return { opens: Math.floor(have / 6), need, beacons: need / (1 + extraPct / 100) };
  }
  const templeLevel = (lv, table) => lv <= 65 ? lv : table[Math.min(lv, 90)] ?? 81;
  return { atLeast, build, slots, tier, stack, crystals, templeLevel };
})();
if (typeof module === 'object') module.exports = VA_CALC;

if (typeof document !== 'undefined') (() => {
  const { build, slots, tier, stack, crystals, templeLevel } = VA_CALC;
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text, on) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (on) e.addEventListener('click', on);
    return e;
  };
  const ico = (name, cls = 'ex-i') => { const i = el('img', cls); i.src = `icons/vaal/${name}.webp`; i.alt = ''; i.loading = 'lazy'; return i; };
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem('va') || '{}') || {}; } catch { saved = {}; }
  const save = () => { try { localStorage.setItem('va', JSON.stringify(saved)); } catch { /* 無痕模式 */ } };
  const P = VA.p, R = Object.fromEntries(VA.rooms.map(r => [r.k, r]));
  const fmt = v => (Math.round(v * 10) / 10).toString();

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
      b.type = 'button';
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
  const priceTag = en => {                       // 「名稱 價格」；沒有行情就只有名稱
    const s = el('span', 'va-pr'), p = P[en];
    if (VA.ico[en]) s.append(ico(VA.ico[en]));
    s.append(p ? `${p.tw} ${p.t}` : en);
    return s;
  };

  // ── 步驟切換 ──
  function show(s) {
    document.querySelectorAll('.va-steps button').forEach(b => { b.classList.toggle('on', b.dataset.s === s); b.setAttribute('aria-selected', b.dataset.s === s); });
    document.querySelectorAll('.va-pane').forEach(p => { p.hidden = p.dataset.p !== s; });
    saved.tab = s; save();
  }
  document.querySelectorAll('.va-steps button').forEach(b => { b.type = 'button'; b.setAttribute('role', 'tab'); b.addEventListener('click', () => show(b.dataset.s)); });

  // ── ① 水晶、神廟等級、搜尋字串 ──
  const took = saved.took || {};                 // 天賦 {節點名: true 或 選項}
  let cry = saved.cry ?? 0, cryP = saved.cryP ?? 0, lv = saved.lv ?? 79;
  function cryOut() {
    const c = crystals(cry, cryP), box = $('vaCryOut');
    const big = el('b', c.opens ? 'va-big' : 'va-big down', c.opens ? `可以開 ${c.opens} 次` : '還不能開');
    box.replaceChildren(big, el('span', '', cry >= 60 ? '已滿 60 顆，再拿會浪費' : `下一次還差 ${c.need} 顆${cryP ? `，平均約 ${fmt(c.beacons)} 座烽塔` : ''}`));
  }
  function lvOut() {
    const plus = $('vaLvT').checked ? 1 : 0, t = templeLevel(lv, VA.lv) + plus, ok = t >= 75;
    const box = $('vaLvOut');
    box.replaceChildren(el('b', 'va-big' + (ok ? '' : ' down'), `神廟等級 ${t}`),
      el('span', '', ok ? '75 以上：建築師的主控台會出皇家通道室，可以打阿茲里' : '不到 75：不會出皇家通道室，打不到阿茲里'));
    if (!ok) { const n = Object.keys(VA.lv).map(Number).find(k => VA.lv[k] + plus >= 75); box.append(el('small', 'muted', `水晶要在區域等級 ${n} 以上的地圖拿`)); }
    box.append(el('small', 'muted', '等級表的對應方式未確認'));
  }
  const picks = saved.picks || {};
  function state(kind) {
    if (!picks[kind]) {
      const on = {};
      VA.on[kind].forEach(n => { const m = VA.mods[kind].find(x => x[0] === n); if (m) on[n] = m[2] ?? true; });
      picks[kind] = { on, all: false };
    }
    return picks[kind];
  }
  function modCard(kind, title, icon) {
    const st = state(kind), card = el('div', 'card va-mod');
    const h = el('h3'); h.append(ico(icon), title); card.append(h);
    const out = el('code', 'ex-out'), len = el('span', 'muted');
    const refresh = () => {
      const rx = build(VA.mods[kind], st.on, st.all);
      out.textContent = rx || '（先勾選詞綴）';
      len.textContent = `${rx.length} / 50 字`; len.className = rx.length > 50 ? 'down' : 'muted';
      saved.picks = picks; save();
    };
    VA.mods[kind].forEach(([name, , def, digits, bad, hint]) => {
      const row = el('div', 'ex-mrow' + (bad ? ' bad' : '')), lab = el('label'), cb = el('input');
      cb.type = 'checkbox'; cb.checked = name in st.on;
      lab.append(cb, el('span', '', (bad ? '避開 ' : '') + name)); row.append(lab);
      if (hint) row.append(el('small', 'muted', hint));
      if (def != null) {
        const num = el('div', 'cx-num');
        stepper(num, () => (typeof st.on[name] === 'number' ? st.on[name] : def), v => { if (name in st.on) { st.on[name] = v; refresh(); } }, 2, 10 ** digits - 1);
        row.append(num);
        cb.addEventListener('change', () => { if (cb.checked) st.on[name] = +num.querySelector('input').value; else delete st.on[name]; refresh(); });
      } else cb.addEventListener('change', () => { if (cb.checked) st.on[name] = true; else delete st.on[name]; refresh(); });
      card.append(row);
    });
    const allBtn = el('button', 'cx-chip' + (st.all ? ' sel' : ''), '全部都要符合', () => { st.all = !st.all; allBtn.classList.toggle('sel', st.all); allBtn.setAttribute('aria-pressed', st.all); refresh(); });
    allBtn.type = 'button'; allBtn.setAttribute('aria-pressed', st.all);
    const act = el('div', 'cx-act'), go = el('button', 'cx-main', '複製', () => { const rx = build(VA.mods[kind], st.on, st.all); if (rx) copy(rx); });
    go.type = 'button'; act.append(go, allBtn, len);
    card.append(out, act); refresh();
    return card;
  }
  let wsN = saved.wsN ?? 6;
  const slotText = () => { const s = slots(wsN); $('vaSlots').textContent = s ? `可放 ${s} 塊碑牌` : '不能放碑牌'; };
  function crystalPane() {
    stepper($('vaCry'), () => cry, v => { cry = v; saved.cry = v; save(); cryOut(); }, 0, 60);
    stepper($('vaCryP'), () => cryP, v => { cryP = v; saved.cryP = v; save(); cryOut(); }, 0, 30);
    stepper($('vaLv'), () => lv, v => { lv = v; saved.lv = v; save(); lvOut(); }, 65, 90);
    $('vaLvT').checked = !!took['訓練和準備'];
    $('vaLvT').addEventListener('change', lvOut);
    stepper($('vaWsN'), () => wsN, v => { wsN = v; saved.wsN = v; save(); slotText(); }, 0, 8);
    cryOut(); lvOut(); slotText();
    $('vaMods').replaceChildren(modCard('tab', '神廟碑牌', 'tablet'), modCard('ws', '換界石', 'temple'));
  }

  // ── ② 天賦 ──
  let goal = saved.goal || 'room', small = saved.small || 0;
  const GATE = { A: '先擊敗建築師', Z: '先擊敗阿茲里' };
  function points() {
    $('vaPts').textContent = `已選 ${Object.keys(took).length + small} 點`;
    saved.took = took; saved.small = small; save();
  }
  function tree() {
    const rec = n => n.goals.includes(goal);
    const list = [...VA.tree].sort((a, b) => rec(b) - rec(a));
    const sm = el('div', 'va-node' + (VA.small.goals.includes(goal) ? ' rec' : ''));
    const smHead = el('div', 'va-nh'); smHead.append(ico(VA.small.ico, 'ex-i lg'), el('b', '', `${VA.small.name} ×${VA.small.n}`));
    const smNum = el('div', 'cx-num'), smOut = el('span', 'va-grow', '');
    const smText = () => { smOut.textContent = `每點 −${VA.small.each}% 神廟不穩定，現在 −${small * VA.small.each}%`; };
    stepper(smNum, () => small, v => { small = v; smText(); points(); }, 0, VA.small.n); smText();
    const smRow = el('div', 'va-row'); smRow.append(smNum, smOut); sm.append(smHead, smRow);
    $('vaTree').replaceChildren(sm, ...list.map(n => {
      const d = el('div', 'va-node' + (rec(n) ? ' rec' : '') + (took[n.n] ? ' on' : ''));
      const lab = el('label', 'va-nh'), cb = el('input'); cb.type = 'checkbox'; cb.checked = !!took[n.n];
      cb.addEventListener('change', () => { if (cb.checked) took[n.n] = took[n.n] || true; else delete took[n.n]; points(); tree(); roomOut(); });
      lab.append(cb, ico(n.i, 'ex-i lg'), el('b', '', n.n));
      if (n.g) lab.append(el('span', 'va-gate', GATE[n.g]));
      if (rec(n)) lab.append(el('span', 'va-rec', '建議'));
      d.append(lab);
      const ul = el('ul', 'va-nt'); n.t.forEach(t => ul.append(el('li', '', t))); d.append(ul);
      if (n.opt.length) {
        const s = el('div', 'ex-seg');
        seg(s, n.opt.map(o => [o, o]), () => took[n.n], v => { took[n.n] = v; cb.checked = true; d.classList.add('on'); points(); });
        d.append(s);
      }
      return d;
    }));
    points();
  }

  // ── ③ 房間卡 ──
  let room = saved.room || '', pick = {}, medal = false, count = 1;
  const roomTag = k => { const r = R[k], s = el('span', 'va-rt'); s.append(ico(r ? r.i : `r-${k}`), r ? r.n : '獻祭室卡'); return s; };
  function devices(r, t) {
    return r.dev.filter(d => t >= d[0] && t <= d[1]).map(([, , name, what, take, gone]) => {
      const d = el('div', 'va-dev'), h = el('div', 'va-row');
      h.append(el('b', '', name));
      if (gone) h.append(el('span', 'va-gate warn', '用後房間不穩定'));
      d.append(h, el('small', 'muted', what));
      const takes = take === 'INFUSER' ? VA.inf : take ? [take] : [];
      if (takes.length) {
        const row = el('div', 'va-drops'); row.append(el('small', 'muted', take === 'INFUSER' ? '拿走＝其中一種（看裝置種類）：' : '拿走＝'));
        takes.forEach(en => row.append(priceTag(en))); d.append(row);
      }
      return d;
    });
  }
  function roomOut() {
    const r = R[room], box = $('vaRoomOut');
    if (!box) return;
    if (!r) return box.replaceChildren();
    const t4 = !!took['超凡進展'];
    const w = r.up.map((g, i) => pick[i] || 0);
    const t = tier(r.base, w, medal, t4, r.max);
    const out = el('div', 'va-box');
    const h = el('div', 'va-row');
    h.append(ico(r.i, 'ex-i lg'), el('b', 'va-rn', r.n), el('small', 'muted', r.en));
    if (r.past) h.append(el('span', 'va-gate', '過去的神廟才有'));
    out.append(h);
    // 放哪裡會升階
    if (r.up.length) {
      out.append(el('small', 'muted', '旁邊已經有（每項 +1 階，最多到 3 階）'));
      r.up.forEach((g, i) => {
        const row = el('div', 'va-row');
        if (g.length === 1) {
          const lab = el('label', 'ex-chk'), cb = el('input'); cb.type = 'checkbox'; cb.checked = !!pick[i];
          cb.addEventListener('change', () => { pick[i] = cb.checked ? g[0][1] : 0; roomOut(); });
          lab.append(cb, ico(`r-${g[0][2]}`), g[0][0]); row.append(lab);
        } else {
          const s = el('div', 'ex-seg');
          seg(s, [[0, '沒有'], ...g.map(([label, wt, k]) => [wt, label, `r-${k}`])], () => pick[i] || 0, v => { pick[i] = v; roomOut(); });
          row.append(s);
        }
        out.append(row);
      });
    }
    if (r.max > 1) {
      const lab = el('label', 'ex-chk'), cb = el('input'); cb.type = 'checkbox'; cb.checked = medal;
      cb.addEventListener('change', () => { medal = cb.checked; roomOut(); });
      lab.append(cb, ico('m-levelup'), '用克特帕托聖徽 +1 階'); out.append(lab);
    }
    // 結果
    const res = el('div', 'va-res');
    res.append(el('b', 'va-big', `第 ${t} 階`), el('b', '', r.names[t - 1] || ''));
    if (t === 4) res.append(el('small', 'muted', '4 階怎麼達成未確認，這裡假設靠聖徽'));
    else if (t === 3 && medal && !t4 && r.max > 3) res.append(el('small', 'muted', '要點「超凡進展」才能到 4 階'));
    out.append(res);
    const v = r.mod[1][t - 1];
    const ul = el('ul', 'va-nt');
    ul.append(el('li', '', `整座神廟：${r.mod[0]} +${v}%`));
    if (r.more[t]) ul.append(el('li', '', r.more[t]));
    if (r.med[t]) ul.append(el('li', '', `可能掉：${r.med[t].join('、')}`));
    out.append(ul, ...devices(r, t));
    // 同類遞減
    const st = el('div', 'va-row'), num = el('div', 'cx-num'), so = el('span', 'va-grow');
    const stText = () => {
      const tot = stack(v, count), flat = v * count;
      so.textContent = count > 3 ? `合計 +${fmt(tot)}%（沒遞減會是 +${flat}%；第 ${count} 間只剩 ${fmt(100 * 0.9 ** (count - 3))}%）` : `合計 +${fmt(tot)}%，第 4 間起每間再打 9 折`;
    };
    stepper(num, () => count, n => { count = n; stText(); }, 1, 12); stText();
    st.append(el('span', '', '同類共幾間'), num, so); out.append(st);
    if (r.gives.length) { const g = el('div', 'va-drops'); g.append(el('small', 'muted', '它會讓旁邊的這些升階：')); r.gives.forEach(k => g.append(roomTag(k))); out.append(g); }
    if (r.notes.length) { const n = el('ul', 'va-nt'); r.notes.forEach(x => n.append(el('li', '', x))); out.append(n); }
    box.replaceChildren(out);
  }
  function rooms() {
    $('vaRooms').replaceChildren(...VA.rooms.map(r => {
      const b = el('button', 'cx-chip va-chip' + (room === r.k ? ' sel' : ''), null, () => { room = room === r.k ? '' : r.k; pick = {}; medal = false; count = 1; saved.room = room; save(); rooms(); });
      b.type = 'button'; b.append(ico(r.i), r.n); b.setAttribute('aria-pressed', room === r.k);
      return b;
    }));
    roomOut();
  }
  function medals() {
    $('vaMed').replaceChildren(...VA.med.map(m => {
      const d = el('div', 'va-loot'), g = el('div', 'va-grow');
      g.append(el('b', '', m.n), el('small', 'muted', m.t), el('div', 'va-use', m.use));
      d.append(ico(m.i, 'ex-i lg'), g);
      return d;
    }));
  }

  // ── ④ 裝置：用還是拿走 ──
  function devList() {
    const rows = [];
    VA.rooms.forEach(r => r.dev.forEach(([lo, hi, name, what, take, gone]) => {
      if (!take) return;
      const takes = (take === 'INFUSER' ? VA.inf : [take]).filter(en => P[en]);
      const best = takes.sort((a, b) => P[b].d - P[a].d)[0];
      rows.push({ r, lo, hi, name, what, gone, takes: take === 'INFUSER' ? VA.inf : [take], d: best ? P[best].d : 0 });
    }));
    VA.rest.filter(x => x.en).forEach(x => rows.push({ rest: x, name: x.n, what: x.t, gone: true, takes: [x.en], d: P[x.en] ? P[x.en].d : 0 }));
    rows.sort((a, b) => b.d - a.d);
    $('vaDev').replaceChildren(...rows.map(x => {
      const d = el('div', 'va-loot'), g = el('div', 'va-grow'), h = el('div', 'va-row');
      h.append(el('b', '', x.name), el('small', 'muted', x.r ? `${x.r.n} ${x.lo === x.hi ? x.lo : `${x.lo}–${x.hi}`} 階` : '限制房間'));
      if (x.gone) h.append(el('span', 'va-gate warn', '用後不穩定'));
      const t = el('div', 'va-drops'); t.append(el('small', 'muted', '拿走＝')); x.takes.forEach(en => t.append(priceTag(en)));
      g.append(h, el('small', 'muted', x.what), t);
      d.append(ico(x.r ? x.r.i : x.rest.i, 'ex-i lg'), g);
      return d;
    }), el('p', 'note', '手上沒有值得賭的東西就拿走賣。會摧毀物品的裝置，放上去的東西要賠得起。'));
  }

  // ── ⑤ 頭目 ──
  function restricted() {
    const want = !!(saved.atz && saved.atz.goal);
    const rows = VA.rest.map(x => ({ x, d: x.en && P[x.en] ? P[x.en].d : 0 })).sort((a, b) => (b.x.n === '皇家通道室') - (a.x.n === '皇家通道室') || b.d - a.d);
    $('vaRest').replaceChildren(...rows.map(({ x }, i) => {
      const d = el('div', 'va-loot' + (i === 0 ? ' best' : '')), g = el('div', 'va-grow');
      g.append(el('b', '', x.n), el('small', 'muted', x.t));
      if (x.note) g.append(el('div', 'va-use', x.note));
      d.append(ico(x.i, 'ex-i lg'), g);
      if (x.en) d.append(priceTag(x.en)); else if (i === 0) d.append(el('span', 'va-pr', want ? '先放這間' : '要打阿茲里就先放'));
      return d;
    }), el('p', 'note', '有標價的可以直接比；其他要看卡片內容。'));
  }
  const ATZ = [['lv', '神廟等級 75 以上', 'r-access'], ['arch', '這座神廟擊敗過建築師', 'r-architect'], ['card', '在主控台放了皇家通道室', 'r-access'],
    ['path', '路徑接到皇家通道室', 'r-garrison'], ['room', '路徑接到阿茲里的密室', 'r-atziri']];
  function atziri() {
    const st = saved.atz || (saved.atz = {}), box = $('vaAtz');
    const out = el('div', 'va-res');
    const refresh = () => {
      const miss = ATZ.filter(([k]) => !st[k]);
      out.replaceChildren(el('b', 'va-big' + (miss.length ? ' down' : ''), miss.length ? `還缺 ${miss.length} 項` : '可以打'),
        el('span', '', miss.length ? `下一步：${miss[0][1]}` : '先把其他房間清完、裝置處理完再進去：打完大部分房間會消失'));
      save();
    };
    box.replaceChildren(...ATZ.map(([k, label, ic]) => {
      const lab = el('label', 'ex-chk va-chk'), cb = el('input'); cb.type = 'checkbox'; cb.checked = !!st[k];
      cb.addEventListener('change', () => { st[k] = cb.checked; refresh(); });
      lab.append(cb, ico(ic), label); return lab;
    }), out);
    refresh();
  }
  function vault() {
    $('vaVault').replaceChildren(...VA.vault.map(u => {
      const d = el('div', 'va-loot'), bar = el('div', 'va-bar'), fill = el('i'); fill.style.width = `${u.p}%`; bar.append(fill);
      const g = el('div', 'va-grow'); g.append(el('b', '', u.n), bar);
      d.append(ico(u.i, 'ex-i lg'), g, el('span', 'va-pr', `約 ${u.p}%`));
      return d;
    }));
  }

  // ── ⑥ 掉落 ──
  function loot() {
    const rows = VA.loot.map(x => ({ ...x, p: P[x.en] })).sort((a, b) => (b.p ? b.p.d : -1) - (a.p ? a.p.d : -1));
    if (!rows.some(x => x.p)) return $('vaLoot').replaceChildren(el('p', 'note', '今天沒有行情資料。'));
    $('vaLoot').replaceChildren(...rows.map(x => {
      const d = el('div', 'va-loot'), g = el('div', 'va-grow');
      g.append(el('b', '', x.p ? x.p.tw : x.en), el('small', 'muted', x.src));
      d.append(ico(x.i, 'ex-i lg'), g);
      if (x.p) {
        const pr = el('span', 'va-pr', x.p.t);
        if (typeof x.p.c === 'number' && Math.abs(x.p.c) >= 1) pr.append(el('small', x.p.c > 0 ? 'up' : 'down', ` ${x.p.c > 0 ? '+' : ''}${Math.round(x.p.c)}%`));
        d.append(pr);
      } else d.append(el('span', 'muted', '沒有行情'));
      return d;
    }), el('p', 'note', '漲跌是 7 天變化。神廟通貨在通貨倉庫頁的通用欄位可疊到 5,000。'));
  }

  // ── 速刷女王逐步示範 ──
  let wstep = 0;
  function walk() {
    const box = $('vaWalk'); if (!box || !VA.walk.length) return;
    const w = VA.walk[wstep], grid = el('div', 'va-grid');
    for (let r = 0; r < 9; r++) for (let c = 0; c < 9; c++) {
      const k = w.c[`${r},${c}`] || '', cell = el('i', k);
      const pic = { a: 'r-architect', k: 'r-access', q: 'r-atziri' }[k];
      if (pic) cell.append(ico(pic, ''));
      grid.append(cell);
    }
    grid.setAttribute('role', 'img'); grid.setAttribute('aria-label', `第 ${wstep + 1} 步的神廟示意圖`);
    const wrap = el('div', 'va-diamond'); wrap.append(grid, el('span', 'va-end q', '阿茲里的密室'), el('span', 'va-end e', '入口'));
    box.replaceChildren(wrap);
    const prev = el('button', 'cp', '上一步', () => { wstep--; walk(); }), next = el('button', 'cx-main', wstep === VA.walk.length - 1 ? '從頭再看' : '下一步', () => { wstep = (wstep + 1) % VA.walk.length; walk(); });
    prev.type = next.type = 'button'; prev.disabled = wstep === 0;
    const nav = el('div', 'va-row'); nav.append(prev, next, el('span', 'muted', `${wstep + 1} / ${VA.walk.length}`));
    $('vaWalkText').replaceChildren(el('b', 'va-wh', `${wstep + 1}　${w.h}`), el('p', '', w.t), nav);
  }
  walk();

  seg($('vaGoal'), VA.goals.map(g => [g.k, g.n, g.i]), () => goal, v => { goal = v; saved.goal = v; save(); tree(); });
  crystalPane(); tree(); rooms(); medals(); devList(); restricted(); atziri(); vault(); loot();
  show(/^[1-6]$/.test(saved.tab) ? saved.tab : '1');
})();
