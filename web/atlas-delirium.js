// 譫妄決策工具：碰到鏡子 → 撿到情感 → 開圖前 → 輿圖起霧 → 點天賦。資料（DL）由 atlas_delirium.py 產生。
// 前半是純計算（DLCore，Node 測試也用），後半是畫面。
const DLCore = (() => {
  const range = (a, first) => a === 9 ? '9' : a === 0 || (first && a === 1) ? '\\d' : `[${a}-9]`;
  const any = k => k > 2 ? `\\d{${k}}` : '\\d'.repeat(k);
  function atLeast(n, digits) {                  // 大於等於 n 的寫法；digits 是最多幾位數（與探險頁相同）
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
  // mods: [[名稱, 搜尋字, 預設, 位數, 是否避開]]；on: {名稱: 門檻或 true}；all: 全部都要有
  function build(mods, on, all, base) {
    const want = [], avoid = [];
    mods.forEach(([name, pat, , digits, bad]) => {
      if (!(name in on)) return;
      (bad ? avoid : want).push(pat.replace('{n}', () => atLeast(on[name], digits)));
    });
    const parts = avoid.length ? [`"!${avoid.join('|')}"`] : [];
    if (base && parts.length + want.length) parts.unshift(`"${base}"`);  // 通用詞綴每種碑牌都有，先限定種類
    if (want.length) parts.push(...(all ? want.map(w => `"${w}"`) : [`"${want.join('|')}"`]));
    return parts.join(' ');
  }
  function money(div, xd) {                      // 與 site_builder.price 相同的顯示規則
    if (div == null) return '-';
    const f = (v, d) => v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
    if (div >= 1 || !xd) return `${f(div, div >= 1 ? 1 : 3)} 神聖石`;
    const ex = div * xd;
    return `${f(ex, ex >= 0.1 ? 1 : 2)} 崇高石`;
  }
  // 滴注：從有價格的情感裡選最多 slots 個（可重複），總價不超過 budget（神聖石），一定含 need，譫妄 % 最高；同分選便宜的
  function bestInstil(list, need, budget, slots = 3) {
    const L = list.filter(e => e.p != null);
    let best = null;
    const walk = (start, picked, cost, pct) => {
      if (picked.length && (!need || picked.some(e => e.k === need))
        && (!best || pct > best.pct || (pct === best.pct && cost < best.cost - 1e-12))) best = { picks: [...picked], cost, pct };
      if (picked.length === slots) return;
      for (let i = start; i < L.length; i++) {
        if (cost + L[i].p > budget + 1e-12) continue;
        picked.push(L[i]); walk(i, picked, cost + L[i].p, pct + L[i].pct); picked.pop();
      }
    };
    walk(0, [], 0, 0);
    return best;
  }
  const instilSum = picks => ({ pct: picks.reduce((s, e) => s + e.pct, 0), cost: picks.every(e => e.p != null) ? picks.reduce((s, e) => s + e.p, 0) : null });
  // 3 合 1：chain 依階級排序的價格陣列（null＝沒價格）；回傳每一階合成後多賺多少（神聖石），不能算的是 null
  const combine = chain => chain.map((p, i) => i + 1 < chain.length && p != null && chain[i + 1] != null ? chain[i + 1] - 3 * p : null);
  // 斷片：n 個斷片直接賣 vs 每 300 個合成幻像異界再賣
  function splinters(n, spl, sim) {
    const sims = Math.floor(n / 300), rest = n % 300;
    const raw = spl != null ? n * spl : null;
    const made = spl != null && sim != null ? sims * sim + rest * spl : null;
    return { sims, rest, raw, made, gain: raw != null && made != null ? made - raw : null, per: spl != null && sim != null ? sim - 300 * spl : null };
  }
  // 迷霧多出來的秒數
  const extraTime = (rares, perRare, uniques, perUnique, flat) => rares * perRare + uniques * perUnique + flat;
  // 輿圖迷霧的譫妄程度代表什麼
  const fogStage = v => v >= 200 ? 3 : v >= 100 ? 2 : v >= 10 ? 1 : 0;
  return { atLeast, build, money, bestInstil, instilSum, combine, splinters, extraTime, fogStage };
})();
if (typeof module !== 'undefined') module.exports = DLCore;

if (typeof document !== 'undefined') (() => {
  const C = DLCore, $ = id => document.getElementById(id);
  function el(tag, cls, text, on) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (on) e.onclick = on;
    return e;
  }
  function ico(name, cls) {                      // 遊戲圖示；delirium/ 底下的檔名，或 ../ 開頭取共用圖示
    const i = el('img', 'ex-i' + (cls ? ' ' + cls : ''));
    i.src = name.startsWith('../') ? `icons/${name.slice(3)}.webp` : `icons/delirium/${name}.webp`; i.alt = ''; i.loading = 'lazy';
    return i;
  }
  const withIco = (tag, cls, icon, text) => { const e = el(tag, cls, text); e.prepend(ico(icon)); return e; };
  const KEY = 'poe2-delirium';
  const saved = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })();
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch { /* 不能存就算了 */ } };
  const money = d => C.money(d, DL.xd);
  const signed = d => (d >= 0 ? '+' : '−') + money(Math.abs(d));
  const unsure = () => el('span', 'dl-q', '未確認');
  const tm = (text, tip) => { const s = el('span', 'tm', text); s.tabIndex = 0; s.dataset.tip = tip; return s; };   // 專有名詞，同 atlas_pages.term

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
  function seg(box, items, get, set) {           // 一排單選按鈕；items: [[值, 文字, 圖示]]
    const draw = () => box.replaceChildren(...items.map(([v, text, icon]) => {
      const b = el('button', v === get() ? 'on' : '', text, () => { set(v); draw(); });
      if (icon) b.prepend(ico(icon));
      b.setAttribute('aria-pressed', v === get());
      return b;
    }));
    draw();
  }
  function stepper(box, get, set, step, min, max, label) {   // − 數字 ＋
    const num = el('input'); num.type = 'text'; num.inputMode = 'decimal'; num.value = get(); num.setAttribute('aria-label', label);
    const put = v => { v = Math.min(max, Math.max(min, Math.round(v * 100) / 100)); set(v); num.value = v; };
    num.oninput = () => { const v = parseFloat(num.value); if (v >= min) set(Math.min(max, v)); };
    box.replaceChildren(el('button', '', '−', () => put((parseFloat(num.value) || 0) - step)), num, el('button', '', '＋', () => put((parseFloat(num.value) || 0) + step)));
  }

  // ── 分頁 ──
  const panes = [...document.querySelectorAll('.dl-pane')], tabs = [...document.querySelectorAll('.dl-steps button')];
  const TAB_ICO = { fog: 'mirror', loot: 'isolation', open: 'tablet', sim: 'simulacrum', tree: 'book' };
  function show(s) {
    panes.forEach(p => { p.hidden = p.dataset.p !== s; });
    tabs.forEach(b => { b.classList.toggle('on', b.dataset.s === s); b.setAttribute('aria-selected', b.dataset.s === s); });
    saved.step = s; save();
  }
  tabs.forEach(b => { b.prepend(ico(TAB_ICO[b.dataset.s])); b.setAttribute('role', 'tab'); b.onclick = () => show(b.dataset.s); });

  // ── 天賦 ──
  let ngoal = saved.ngoal || 's';
  const got = new Set(saved.nodes || []);
  function nodes() {
    const next = DL.nodes.find(n => !got.has(n.n));
    const pts = el('div');
    pts.append(el('b', '', `${got.size} / ${DL.nodes.length}`), el('span', 'muted', next ? ` 下一個：${next.n}（累計約 ${next.at} 點）` : ' 全部點完'));
    const how = el('p', 'note');
    how.append(ico('book'), '點數：狂亂知識之書 I–IV 各 2 點、凋萎敗柳周圍的地圖、巔峰頭目每次 3 點 ', unsure(), '（Maxroll 寫 2 點）；整棵 31 點。');
    $('dlPts').replaceChildren(pts, how);
    $('dlNodes').replaceChildren(...DL.nodes.map(n => {
      const key = n.g.includes(ngoal), li = el('li', 'dl-node' + (got.has(n.n) ? ' done' : '') + (key ? ' key' : '')), box = el('input'), lab = el('label');
      box.type = 'checkbox'; box.checked = got.has(n.n);
      box.onchange = () => { box.checked ? got.add(n.n) : got.delete(n.n); saved.nodes = [...got]; save(); nodes(); };
      const head = el('span', 'dl-nh'); head.append(ico('node'), el('b', '', n.n));
      if (key) head.append(el('span', 'cat hot', '關鍵'));
      if (n.req) head.append(el('span', 'dl-req', `先${n.req}`));
      head.append(el('small', 'muted', `約 ${n.at} 點`));
      const body = el('span', 'dl-nb'); body.append(head, el('span', 'dl-ne', n.e));
      lab.append(box, body); li.append(lab);
      return li;
    }));
  }
  seg($('dlNodeGoal'), DL.ngoals.map(g => [g.k, g.t, g.i]), () => ngoal, v => { ngoal = v; saved.ngoal = v; save(); nodes(); });

  // ── 開圖：搜尋字串 ──
  let scene = saved.scene || 0;
  const picks = saved.picks || {};
  function state(kind) {
    const key = `${scene}.${kind}`;
    if (!picks[key]) {
      const on = {};
      DL.scen[scene][kind].forEach(n => { const m = DL.mods[kind].find(x => x[0] === n); if (m) on[n] = m[2] ?? true; });
      picks[key] = { on, all: false };
    }
    return picks[key];
  }
  function modCard(kind, title, icon) {
    const st = state(kind), M = DL.mods[kind], card = el('div', 'card ex-mod');
    const out = el('code', 'ex-out'), len = el('span', 'muted'), allBtn = el('button', 'cp');
    const refresh = () => {
      const rx = C.build(M, st.on, st.all, kind === 'tab' ? '譫妄' : '');
      out.textContent = rx || '先勾選詞綴';
      len.textContent = rx ? `${rx.length} 字` : ''; len.className = rx.length > 50 ? 'down' : 'muted';
      if (rx.length > 50) len.textContent += '，太長，少選一個';
      allBtn.hidden = M.filter(m => !m[4] && m[0] in st.on).length < 2; allBtn.textContent = st.all ? '全部都有才亮' : '有任一個就亮';
      saved.picks = picks; save();
    };
    allBtn.onclick = () => { st.all = !st.all; refresh(); };
    const rows = M.map(([name, , def, digits, bad, hint]) => {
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
    act.append(el('button', 'cx-main', '複製', () => { const rx = C.build(M, st.on, st.all, kind === 'tab' ? '譫妄' : ''); if (rx) copy(rx); }), allBtn, len,
      el('button', 'cx-link', '還原預設', () => { delete picks[`${scene}.${kind}`]; mods(); }));
    const h = el('h3', '', title); h.prepend(ico(icon, 'lg'));
    card.append(h, ...rows, out, act);
    refresh();
    return card;
  }
  function mods() { $('dlMods').replaceChildren(modCard('ws', '換界石', '../waystone'), modCard('tab', '譫妄碑牌', 'tablet')); }
  seg($('dlScen'), DL.scen.map((s, i) => [i, s.name]), () => scene, v => { scene = v; saved.scene = v; save(); mods(); });

  // ── 開圖：滴注 ──
  const ALL = [...DL.emo, ...DL.pot].map(e => ({ ...e, p: e.p ? e.p.d : null }));
  const byK = Object.fromEntries(ALL.map(e => [e.k, e]));
  const priced = ALL.some(e => e.p != null);
  let igoal = saved.igoal || 'splinter', budget = saved.budget ?? 100, slots = (saved.slots || []).filter(k => byK[k]);
  function suggest() {
    const need = DL.goals.find(g => g.k === igoal).need;
    const best = priced && DL.xd ? C.bestInstil(DL.emo.map(e => byK[e.k]), need, budget / DL.xd) : null;
    slots = best ? best.picks.map(e => e.k) : need ? [need] : [];
    saved.slots = slots; save(); instil();
    return best;
  }
  function instil() {
    const list = slots.map(k => byK[k]), sum = C.instilSum(list);
    $('dlSlots').replaceChildren(...[0, 1, 2].map(i => {
      const e = list[i], b = el('button', 'dl-slot' + (e ? ' on' : ''), e ? e.tw : '空', () => { if (e) { slots.splice(i, 1); saved.slots = slots; save(); instil(); } });
      if (e) { b.prepend(ico(e.k, 'lg')); b.append(el('small', '', `${e.pct}%`)); b.title = '點一下拿掉'; }
      return b;
    }));
    const out = el('div');
    if (list.length) {
      const big = el('div', 'dl-big'); big.append(`譫妄 ${sum.pct}% `, unsure());
      if (sum.cost != null) big.append(el('span', 'muted', ` 每張 ${money(sum.cost)}`));
      if (sum.cost != null && DL.xd && sum.cost * DL.xd > budget + 1e-9) big.append(el('span', 'dl-q', '超出預算'));
      const ul = el('ul', 'dl-bonus');
      const count = {}; list.forEach(e => { if (e.b) count[e.k] = (count[e.k] || 0) + 1; });
      Object.entries(count).forEach(([k, n]) => { const li = withIco('li', '', k, byK[k].b + (n > 1 ? ` ×${n}` : '')); ul.append(li); });
      out.append(big, ul);
    } else out.append(el('p', 'note', priced ? '預算內沒有組合，往上調或自己點下面的情感。' : '今天沒有價格，自己點下面的情感。'));
    $('dlInsOut').replaceChildren(out);
    $('dlPick').replaceChildren(...ALL.map(e => {
      const b = el('button', 'dl-emo', null, () => { if (slots.length < 3) { slots.push(e.k); saved.slots = slots; save(); instil(); } else toast('最多 3 個，先點上面的拿掉一個'); });
      b.append(ico(e.k, 'lg'), el('b', '', e.tw), el('small', 'muted', `${e.pct}%｜${e.p != null ? money(e.p) : '無價格'}`));
      if (e.b) b.title = e.b;
      return b;
    }));
  }
  { const h = $('dlInsH'); h.textContent = '滴注換界石'; h.prepend(ico('despair', 'lg')); h.append(el('small', 'muted', ' 最多 3 個、% 相加 '), unsure()); }
  seg($('dlInsGoal'), DL.goals.map(g => [g.k, g.t, g.need]), () => igoal, v => { igoal = v; saved.igoal = v; suggest(); });
  if (priced && DL.xd) stepper($('dlBudget'), () => budget, v => { budget = v; saved.budget = v; suggest(); }, 5, 0, 99999, '每張圖預算');
  else { $('dlBudget').parentElement.hidden = true; }

  // ── 迷霧 ──
  const RULES = [['mirror', '碰鏡子後沿迷霧流動的方向走，一定會到頭目'], ['boss', '頭目固定是 100% 譫妄'],
    ['decanter', '離開迷霧超過 4 秒就結束'], ['splinter', '斷片在打怪當下直接掉，不用等結束']];
  $('dlRules').replaceChildren(...RULES.map(([i, t]) => withIco('span', 'dl-rule', i, t)));
  let sgoal = saved.sgoal || 's';
  const SKIP = { e: ['s-orange'], s: [], l: [] };      // 只刷情感時不必為了頭目碎片停下來
  function shards() {
    $('dlShards').replaceChildren(...DL.shards.map(s => {
      const skip = SKIP[sgoal].includes(s.i), row = el('div', 'dl-shard');
      const v = el('span', 'dl-v ' + (skip ? 'no' : s.do === '踩' ? 'go' : 'ok'), skip ? '跳過' : s.do);
      const mid = el('span', 'dl-sm'); mid.append(el('b', '', `${s.c}｜${s.k}`)); if (s.u) mid.append(unsure()); mid.append(el('span', 'muted', s.d));
      row.append(ico(s.i, 'lg'), mid, v);
      return row;
    }));
  }
  seg($('dlShardGoal'), DL.ngoals.map(g => [g.k, g.t, g.i]), () => sgoal, v => { sgoal = v; saved.sgoal = v; save(); shards(); });
  const T = Object.assign({ rares: 20, per: 4, uniq: 2, node: true, flat: 0 }, saved.time || {});
  function time() {
    const row = (label, key, step, max, unit) => {
      const r = el('div', 'dl-row'), n = el('div', 'cx-num');
      stepper(n, () => T[key], v => { T[key] = v; saved.time = T; save(); out(); }, step, 0, max, label);
      r.append(el('span', 'muted', label), n, el('span', 'muted', unit));
      return r;
    };
    const chk = el('label', 'ex-chk'), box = el('input'); box.type = 'checkbox'; box.checked = T.node;
    box.onchange = () => { T.node = box.checked; saved.time = T; save(); out(); };
    chk.append(box, ico('node'), el('span', '', '已點「來吧！面對我！」（傳奇怪暫停 10 秒）'));
    const out = () => { $('dlTimeOut').textContent = `多 ${C.extraTime(T.rares, T.per, T.uniq, T.node ? 10 : 0, T.flat)} 秒`; };
    $('dlTime').replaceChildren(row('殺幾隻稀有怪', 'rares', 5, 999, '隻'), row('碑牌：殺稀有怪暫停', 'per', 1, 5, '秒（3–5）'),
      row('殺幾隻傳奇怪', 'uniq', 1, 99, '隻'), chk, row('碑牌：消散前額外持續', 'flat', 1, 12, '秒（6–12）'));
    out();
  }

  // ── 幻像異界 ──
  const sim = DL.sim ? DL.sim.d : null, spl = DL.spl ? DL.spl.d : null;
  { const h = $('dlFogH'); h.textContent = '輿圖迷霧到幾 % 了'; h.prepend(ico('mirror', 'lg')); }
  const FOG = [
    ['還沒有迷霧', ['在迷霧裡殺地圖頭目，鄰近地圖有機率出現宏偉之鏡（小天賦每點 +5%）。', '進宏偉之鏡的地圖，殺掉兩隻頭目，選一張圖當迷霧中心。']],
    ['繼續刷', ['迷霧裡的每張圖都是譫妄圖。殺稀有怪和地圖頭目會把整片迷霧的 % 往上推。', '到 100% 才能放幻像異界。']],
    ['可以打幻像異界', ['剩下的地圖有一張變成幻像異界。', '手上的幻像異界也可以右鍵放到這片迷霧的任何一張圖。', '超過 100% 怪只會變強，怪物群不再變多（Gamerch）。']],
    ['到頂了', ['200% 是上限，怪最強。先把幻像異界打掉。']],
  ];
  function fog() {
    const v = +$('dlFog').value, st = C.fogStage(v), [title, lines] = FOG[st];
    $('dlFogV').textContent = `${v}%`; saved.fog = v; save();
    const head = el('div', 'dl-v ' + (st >= 2 ? 'go' : st === 1 ? 'ok' : 'no'), title), ul = el('ul', 'tips');
    lines.forEach(t => ul.append(el('li', '', t)));
    $('dlFogOut').replaceChildren(head, ul);
  }
  $('dlFog').value = saved.fog ?? 10; $('dlFog').oninput = fog;
  let splN = saved.splN ?? 300;
  function splinter() {
    const r = C.splinters(splN, spl, sim), out = el('div');
    if (r.per == null) out.append(el('p', 'note', '今天沒有價格。300 個斷片合成 1 張幻像異界。'));
    else {
      out.append(el('div', 'dl-v ' + (r.per > 0 ? 'go' : 'no'), r.per > 0 ? '湊滿 300 再賣' : '直接賣斷片'));
      const ul = el('ul', 'dl-bonus');
      ul.append(withIco('li', '', 'splinter', `${splN} 個直接賣：${money(r.raw)}`),
        withIco('li', '', 'simulacrum', `合成 ${r.sims} 張＋剩 ${r.rest} 個：${money(r.made)}（${signed(r.gain)}）`),
        withIco('li', '', 'splinter', `買 300 個合成再賣：每張 ${signed(r.per)}`));
      if (r.rest && r.per > 0) ul.append(withIco('li', '', 'splinter', `再補 ${300 - r.rest} 個就多一張（${money((300 - r.rest) * spl)}）`));
      out.append(ul);
    }
    $('dlSplOut').replaceChildren(out);
  }
  { const h = $('dlSplH'); h.textContent = '斷片：賣還是合成'; h.prepend(ico('splinter', 'lg')); }
  stepper($('dlSplN'), () => splN, v => { splN = Math.round(v); saved.splN = splN; save(); splinter(); }, 50, 0, 99999, '手上斷片');
  {
    const h = $('dlSimH'); h.textContent = '幻像異界：打還是賣'; h.prepend(ico('simulacrum', 'lg'));
    const out = $('dlSimOut');
    if (sim != null) { const b = el('div', 'dl-big', `賣掉 ${money(sim)}`); out.append(b, el('p', 'note', '自己打要掉出超過這個價值才划算；沒有公開掉率。')); }
    const ul = el('ul', 'dl-bonus');
    ul.append(withIco('li', '', 'simulacrum', '7 波；要點「你不能就這樣醒來。」波次之間才有選項'));
    DL.waves.forEach(w => ul.append(withIco('li', '', 's-purple', `${w.n}：${w.d}`)));
    const drop = withIco('li', '', 'megalo', '打完：妄想症或嗓音珠寶、渡鴉之映 0–2 個 '); drop.append(unsure());
    ul.append(drop, withIco('li', '', 'raven', '渡鴉之映拿到凋萎敗柳的鏡子，打巔峰頭目渡鴉欺詐者（輿圖天賦 3 點）'));
    out.append(ul);
  }

  // ── 賣情感 ──
  function sell() {
    const box = $('dlSell');
    if (!priced) return box.replaceChildren(el('p', 'note', '今天沒有情感的價格。'));
    const gains = C.combine(DL.emo.map(e => e.p ? e.p.d : null));
    const tbl = (head, rows) => {
      const wrap = el('div', 'tbl dl-tbl'), t = el('table'), tr = el('tr');
      head.forEach(h => tr.append(el('th', '', h)));
      const thead = el('thead'), tb = el('tbody'); thead.append(tr); rows.forEach(r => tb.append(r)); t.append(thead, tb); wrap.append(t);
      return wrap;
    };
    const chg = c => el('span', c == null ? 'muted' : c > 0 ? 'up' : c < 0 ? 'down' : 'muted', c == null ? '-' : `${c > 0 ? '+' : ''}${c.toFixed(0)}%`);
    const cell = (...kids) => { const td = el('td'); td.append(...kids); return td; };
    const rows = DL.emo.map((e, i) => {
      const tr = el('tr'), g = gains[i], next = DL.emo[i + 1];
      let verdict;
      if (!e.p) verdict = el('span', 'muted', '無價格');
      else if (g == null) verdict = el('span', 'dl-v ok', '直接賣');
      else if (g > 0.05 * 3 * e.p.d) { verdict = el('span', 'dl-v go', '3 合 1'); verdict.title = `3 個 → 1 個${next.tw}`; }
      else verdict = el('span', 'dl-v ok', '直接賣');
      const note = g != null ? el('small', g > 0 ? 'up' : 'muted', ` ${signed(g)}`) : '';
      tr.append(cell(ico(e.k, 'lg'), el('b', '', e.tw)), cell(e.p ? money(e.p.d) : '-'), cell(chg(e.p ? e.p.c : null)), cell(verdict, note));
      return tr;
    });
    const pot = DL.pot.map(e => {
      const tr = el('tr');
      tr.append(cell(ico(e.k, 'lg'), el('b', '', e.tw)), cell(e.p ? money(e.p.d) : '-'), cell(chg(e.p ? e.p.c : null)), cell(el('span', 'muted', `${e.from}傳奇怪 5%`)));
      return tr;
    });
    const anc = [...DL.emo, ...DL.pot].filter(e => e.a).map(e => {
      const tr = el('tr');
      tr.append(cell(ico(e.k, 'lg'), el('b', '', '遠古' + e.tw)), cell(money(e.a.d)), cell(chg(e.a.c)));
      return tr;
    });
    const hint = el('p', 'note'); hint.append('3 個同種在', tm('重鑄台', '把 3 個同種物品換成 1 個的工作台'), '合成下一階 ', unsure(), '；多賺超過 5% 才建議合成，後面是合成後比直接賣 3 個多的金額。');
    const kids = [hint, tbl(['情感', '今天', '7 日', '怎麼處理'], [...rows, ...pot])];
    if (anc.length) { const d = el('details', 'ex-more'); d.append(el('summary', '', '遠古情感（時迭珠寶用，直接賣）'), tbl(['情感', '今天', '7 日'], anc)); kids.push(d); }
    box.replaceChildren(...kids);
  }

  nodes(); mods(); shards(); time(); fog(); splinter(); sell();
  if (saved.slots && saved.slots.length) instil(); else suggest();
  show(saved.step in TAB_ICO ? saved.step : tabs[0].dataset.s);
})();
