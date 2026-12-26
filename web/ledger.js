// 記帳頁：填一輪的掉落、張數、時間、成本，用今天行情算每小時淨收益；紀錄存在 localStorage，依玩法彙總。
(async () => {
  const rows = await (await fetch('data.json')).json();
  const byId = new Map(rows.map(r => [r.id, r]));
  const byName = new Map();
  rows.forEach(r => { byName.set(r.tw, r); byName.set(r.en.toLowerCase(), r); });
  const CAT = {Ritual: '儀式', Delirium: '譫妄', Breach: '裂痕', Abyss: '深淵', Expedition: '探險'};
  const THIN = 10;  // 估計成交額低於這個數的物品，標成「難賣」
  const NAME = Object.fromEntries(MECHS);
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const num = v => Math.max(0, parseFloat(v) || 0);
  const fmt = d => {
    const a = Math.abs(d), sign = d < 0 ? '−' : '';
    return a >= 1 ? `${sign}${a.toLocaleString(undefined, {maximumFractionDigits: 1})} 神聖石` : `${sign}${(a * XD).toFixed(a * XD >= 10 ? 0 : 1)} 崇高石`;
  };
  const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) || d; } catch (e) { return d; } };
  const store = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };

  let st = load('ledger-draft', {m: MECHS[0][0], maps: '', min: '', cost: '', extra: '', items: [], t0: null});
  let log = load('ledger-log', []);
  st.items = st.items.filter(i => byId.has(i.id));

  $('lg-m').innerHTML = MECHS.map(([k, t]) => `<option value='${esc(k)}'>${esc(t)}</option>`).join('');
  $('lg-dl').innerHTML = rows.filter(r => r.div).map(r => `<option value='${esc(r.tw)}'>`).join('');
  const FIELDS = {'lg-m': 'm', 'lg-maps': 'maps', 'lg-min': 'min', 'lg-cost': 'cost', 'lg-extra': 'extra'};
  for (const [id, k] of Object.entries(FIELDS)) {
    $(id).value = st[k];
    $(id).oninput = () => { st[k] = $(id).value; if (k === 'm') chips(); sum(); };
  }

  function add(r, qty, focus) {
    const it = st.items.find(i => i.id === r.id);
    if (it) it.qty = num(it.qty) + qty; else st.items.push({id: r.id, qty});
    items(focus ? r.id : null);
  }

  function chips() {
    const cat = CAT[st.m];
    const top = cat ? rows.filter(r => r.cat === cat && r.div && (r.vol || 0) >= THIN).sort((a, b) => b.div - a.div).slice(0, 10) : [];
    $('lg-chips').innerHTML = top.map(r => `<button class='lg-chip' data-id='${esc(r.id)}'>${esc(r.tw)}</button>`).join('');
  }
  $('lg-chips').onclick = e => { const b = e.target.closest('[data-id]'); if (b) add(byId.get(b.dataset.id), 1, true); };

  function items(focusId) {
    $('lg-items').innerHTML = st.items.map(i => {
      const r = byId.get(i.id), thin = (r.vol || 0) < THIN || r.flag === '高估';
      return `<div class='lg-row' data-id='${esc(i.id)}'><span>${esc(r.tw)}${thin ? " <em title='成交很少或標價偏高，可能賣不到這個價'>難賣</em>" : ''}</span>`
        + `<input type='number' min='0' inputmode='numeric' value='${esc(i.qty)}' aria-label='${esc(r.tw)} 數量'>`
        + `<b></b><button class='lg-x' aria-label='移除 ${esc(r.tw)}'>×</button></div>`;
    }).join('');
    if (focusId) { const el = $('lg-items').querySelector(`[data-id="${CSS.escape(focusId)}"] input`); if (el) { el.focus(); el.select(); } }
    sum();
  }
  $('lg-items').oninput = e => {
    const row = e.target.closest('.lg-row');
    st.items.find(i => i.id === row.dataset.id).qty = e.target.value;
    sum();
  };
  $('lg-items').onclick = e => {
    if (!e.target.classList.contains('lg-x')) return;
    st.items = st.items.filter(i => i.id !== e.target.closest('.lg-row').dataset.id);
    items();
  };

  function calc() {
    let loot = 0, thin = 0;
    for (const i of st.items) {
      const r = byId.get(i.id), v = r.div * num(i.qty);
      loot += v;
      if ((r.vol || 0) < THIN || r.flag === '高估') thin += v;
    }
    const net = loot + num(st.extra) - num(st.cost), maps = num(st.maps), min = num(st.min);
    return {loot, thin, net, maps, min, perMap: maps ? net / maps : null, perHour: min ? net / min * 60 : null};
  }

  function sum() {
    store('ledger-draft', st);
    const c = calc();
    $('lg-items').querySelectorAll('.lg-row').forEach(row => {
      const i = st.items.find(x => x.id === row.dataset.id);
      row.querySelector('b').textContent = fmt(byId.get(i.id).div * num(i.qty));
    });
    const kpi = (l, v, s) => `<div class='kpi'><div class='k-l'>${l}</div><div class='k-v'>${v}</div><div class='k-s'>${s}</div></div>`;
    $('lg-sum').innerHTML = `<div class='kpis'>`
      + kpi('每小時', c.perHour == null ? '—' : fmt(c.perHour), c.perHour == null ? '填分鐘數才算得出來' : `${c.min} 分鐘`)
      + kpi('每張圖', c.perMap == null ? '—' : fmt(c.perMap), c.perMap == null ? '填張數才算得出來' : `${c.maps} 張`)
      + kpi('這一輪淨收益', fmt(c.net), `掉落 ${fmt(c.loot)}${c.thin ? `，其中 ${fmt(c.thin)} 難賣` : ''}`) + `</div>`;
  }

  // 搜尋框：選到或打完整名稱就加入
  function tryAdd() {
    const v = $('lg-q').value.trim(), r = byName.get(v) || byName.get(v.toLowerCase());
    if (!r || !r.div) return false;
    $('lg-q').value = '';
    add(r, 1, true);
    return true;
  }
  $('lg-q').oninput = tryAdd;
  $('lg-q').onkeydown = e => { if (e.key === 'Enter' && !tryAdd()) msg('行情資料裡沒有這項，改填到「其他收入」'); };

  // 在頁面任何地方貼上遊戲的物品文字：可堆疊物品直接加入
  document.addEventListener('paste', e => {
    const text = (e.clipboardData || window.clipboardData).getData('text').replace(/\r/g, '');
    if (!/稀有度[:：]|Rarity:/.test(text)) return;
    e.preventDefault();
    let ok = 0, miss = 0, last = null;
    for (const b of text.split(/(?=^物品種類[:：]|^Item Class:)/m).filter(s => /稀有度[:：]|Rarity:/.test(s))) {
      const lines = b.split('\n').map(s => s.trim());
      const name = lines[lines.findIndex(l => /^(稀有度|Rarity)[:：]/.test(l)) + 1] || '';
      const r = byName.get(name) || byName.get(name.toLowerCase());
      const stack = +(b.match(/(堆疊數量|Stack Size)[:：]\s*([\d,]+)/)?.[2] || '1').replace(/,/g, '');
      if (r && r.div) { add(r, stack, false); ok++; last = r.tw; } else miss++;
    }
    msg(ok ? `已加入 ${last}${ok > 1 ? ` 等 ${ok} 項` : ''}${miss ? `；${miss} 項沒有行情` : ''}` : '這件沒有行情，賣掉後填到「其他收入」');
  });

  let msgT;
  function msg(t) { $('lg-msg').textContent = t; clearTimeout(msgT); msgT = setTimeout(() => { $('lg-msg').textContent = ''; }, 4000); }

  // 計時：開始後重新整理也不會斷
  function tick() {
    if (!st.t0) { $('lg-timer').textContent = '計時'; return; }
    const s = Math.floor((Date.now() - st.t0) / 1000);
    $('lg-timer').textContent = `停止 ${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
  }
  $('lg-timer').onclick = () => {
    if (st.t0) {
      st.min = String(Math.round((num(st.min) + (Date.now() - st.t0) / 60000) * 10) / 10);
      st.t0 = null;
      $('lg-min').value = st.min;
    } else st.t0 = Date.now();
    tick(); sum();
  };
  setInterval(tick, 1000);

  $('lg-save').onclick = () => {
    const c = calc();
    if (st.t0) { msg('計時還在跑，先按停止'); return; }
    if (!c.min) { msg('先填花了幾分鐘'); $('lg-min').focus(); return; }
    const d = new Date(), day = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    log.unshift({d: day, m: st.m, maps: c.maps, min: c.min, net: Math.round(c.net * 1000) / 1000});
    store('ledger-log', log);
    st = {m: st.m, maps: '', min: '', cost: '', extra: '', items: [], t0: null};
    for (const [id, k] of Object.entries(FIELDS)) $(id).value = st[k];
    items(); history(); msg('已存');
  };
  $('lg-clear').onclick = () => {
    st = {m: st.m, maps: '', min: '', cost: '', extra: '', items: [], t0: null};
    for (const [id, k] of Object.entries(FIELDS)) $(id).value = st[k];
    tick(); items();
  };

  function history() {
    if (!log.length) { $('lg-log').innerHTML = "<p class='note'>還沒有紀錄。每種玩法存幾輪之後，這裡會排出哪個玩法你打起來最賺。</p>"; return; }
    const g = {};
    for (const e of log) { const x = g[e.m] || (g[e.m] = {net: 0, min: 0, maps: 0, n: 0}); x.net += e.net; x.min += e.min; x.maps += e.maps; x.n++; }
    const top = Object.entries(g).map(([m, x]) => [m, x, x.net / x.min * 60]).sort((a, b) => b[2] - a[2]);
    const best = Math.max(...top.map(t => t[2]), 0) || 1;
    $('lg-log').innerHTML = `<div class='lg-rank'>` + top.map(([m, x, h]) =>
      `<div><span>${esc(NAME[m] || m)}</span><i><u style='width:${Math.max(0, h / best * 100).toFixed(1)}%'></u></i><b>${fmt(h)}／小時</b>`
      + `<small>${x.n} 輪，${x.maps} 張，${Math.round(x.min)} 分鐘${x.min < 60 ? '，樣本少' : ''}</small></div>`).join('') + `</div>`
      + `<details class='lg-all'><summary>全部紀錄（${log.length}）</summary><div class='tbl'><table><thead><tr><th>日期</th><th>玩法</th><th>張數</th><th>分鐘</th><th>淨收益</th><th>每小時</th><th></th></tr></thead><tbody>`
      + log.map((e, i) => `<tr><td>${esc(e.d)}</td><td>${esc(NAME[e.m] || e.m)}</td><td>${e.maps || '-'}</td><td>${e.min}</td><td>${fmt(e.net)}</td><td>${fmt(e.net / e.min * 60)}</td>`
        + `<td><button class='lg-x' data-i='${i}' aria-label='刪除這筆'>×</button></td></tr>`).join('') + `</tbody></table></div></details>`;
  }
  $('lg-log').onclick = e => {
    if (!e.target.classList.contains('lg-x')) return;
    const open = $('lg-log').querySelector('.lg-all').open;
    log.splice(+e.target.dataset.i, 1);
    store('ledger-log', log);
    history();
    const d = $('lg-log').querySelector('.lg-all'); if (d) d.open = open;
  };

  chips(); items(); tick(); history();
})();
