// regex 頁：一鍵複製卡片＋自己組合。詞綴目錄在 regex_mods.py。
(() => {
  const $ = id => document.getElementById(id);
  const SOFT = 50, KEY = 'poe2-regex-mine';
  const range = (a, first) => a === 9 ? '9' : a === 0 || (first && a === 1) ? '\\d' : `[${a}-9]`;   // 首位不會是 0，所以 1-9 可寫成 \d
  const any = k => k > 2 ? `\\d{${k}}` : '\\d'.repeat(k);

  // 大於等於 n 的寫法；digits 是這個詞綴最多幾位數
  function atLeast(n, digits) {
    const s = String(n), L = s.length, out = [];
    let cut = L - 1;                              // 尾端的 0 不必展開：30 → [3-9]\d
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

  const esc = w => w.replace(/["“”]/g, '').replace(/[\\^$.|?*+()[\]{}]/g, '\\$&');
  const pattern = (m, n) => m[2] === null ? m[1] : m[1].replace('{n}', () => atLeast(n, m[3]));
  const find = (tab, name) => CX.mods[tab].find(m => m[0] === name);
  const danger = (tab, m) => tab === '換界石' && m[2] === null;     // 換界石的怪物詞綴，預設是要避開
  const top = m => 10 ** m[3] - 1;

  // 組合：{tab, all, pick: [{name, no, n}]}；目錄沒有的字，name 就是那個字
  function build(st) {
    const rx = p => { const m = find(st.tab, p.name); return m ? pattern(m, p.n) : esc(p.name); };
    const want = st.pick.filter(p => !p.no).map(rx), avoid = st.pick.filter(p => p.no).map(rx);
    const parts = avoid.length ? [`"!${avoid.join('|')}"`] : [];
    if (want.length) parts.push(...(st.all ? want.map(w => `"${w}"`) : [`"${want.join('|')}"`]));
    return parts.join(' ');
  }
  function title(st) {
    const t = p => p.name + (p.n ? ` ${p.n}+` : '');
    const want = st.pick.filter(p => !p.no).map(t), avoid = st.pick.filter(p => p.no).map(p => p.name);
    return [want.join(st.all ? '、' : ' 或 '), avoid.length && `避開${avoid.join('、')}`].filter(Boolean).join('，');
  }

  // 照遊戲的規則判斷：每組引號都要成立，! 開頭是不能出現
  const hits = (rx, text) => [...rx.matchAll(/"(!?)([^"]*)"/g)].every(t => new RegExp(t[2], 'i').test(text) !== !!t[1]);

  const tabs = Object.keys(CX.mods), work = {};
  tabs.forEach(t => { work[t] = { tab: t, all: false, pick: [] }; });
  let st = work[tabs[0]];

  function load() {
    try {
      const v = JSON.parse(localStorage.getItem(KEY));
      return Array.isArray(v) ? v.filter(x => x && CX.mods[x.tab] && Array.isArray(x.pick)) : [];
    } catch { return []; }
  }
  function store(list) {
    try { localStorage.setItem(KEY, JSON.stringify(list)); return true; } catch { return false; }
  }
  function el(tag, cls, text, on) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    if (on) e.onclick = on;
    return e;
  }
  let timer;
  function toast(text, ms = 2200) {
    $('cxToast').textContent = text; $('cxToast').classList.add('on');
    clearTimeout(timer); timer = setTimeout(() => $('cxToast').classList.remove('on'), ms);
  }
  function oldCopy(rx) {                          // 不需要剪貼簿權限，嵌入式瀏覽器也能用
    const back = document.activeElement, t = el('textarea', 'cx-tmp');
    t.value = rx; document.body.append(t); t.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch { /* 改用新的方式 */ }
    t.remove(); back?.focus({ preventScroll: true });
    return ok;
  }
  async function copy(rx) {
    let ok = oldCopy(rx);
    if (!ok) try { await navigator.clipboard.writeText(rx); ok = true; } catch { /* 兩種都被擋 */ }
    toast(ok ? '已複製，到遊戲按 Ctrl+F 貼上' : `瀏覽器擋住複製，請手動選取：${rx}`, ok ? 2200 : 15000);
  }

  function cards() {
    const card = (name, note, rx) => {
      const b = el('button', 'cx-card', '', () => copy(rx));
      b.append(el('b', '', name), el('span', '', note));
      return b;
    };
    const mine = load().map((s, i) => {
      const w = el('div', 'cx-own'), t = title(s);
      const edit = el('button', '', '修改', () => { work[s.tab] = structuredClone(s); st = work[s.tab]; render(); $('composer').scrollIntoView({ block: 'start' }); });
      const del = el('button', '', '刪除', () => {
        const before = load(); store(before.filter((_, k) => k !== i)); cards(); toast('已刪除');
      });
      edit.setAttribute('aria-label', `修改 ${t}`); del.setAttribute('aria-label', `刪除 ${t}`);
      const row = el('div', 'cx-ops'); row.append(edit, del);
      w.append(card(t, `我的${s.tab}`, build(s)), row);
      return w;
    });
    $('cxCards').replaceChildren(...mine, ...CX.quick.map(q => card(...q)));
    $('cxSets').replaceChildren(...CX.sets.map(([name, list]) => {
      const s = el('section'), grid = el('div', 'cx-cards');
      grid.append(...list.map(q => card(...q)));
      s.append(el('h2', '', name), grid);
      return s;
    }));
  }

  function add(name, no, n) {
    if (!st.pick.some(p => p.name === name)) st.pick.push({ name, no, n });
    $('cxFind').value = ''; render();
  }

  function row(p) {
    const m = find(st.tab, p.name), r = el('div', 'cx-row' + (p.no ? ' no' : ''));
    const flip = el('button', 'cx-flip', p.no ? '不要' : '要', () => { p.no = !p.no; render(); });
    flip.title = '點一下切換要／不要';
    flip.setAttribute('aria-label', `${p.name}：${p.no ? '不要' : '要'}，點一下切換`);
    r.append(flip, el('span', 'cx-name', p.name));
    if (p.n) {
      const step = top(m) > 9 ? 5 : 1, num = el('input');
      const set = v => { p.n = Math.min(top(m), Math.max(1, v)); num.value = p.n; output(); };
      num.type = 'text'; num.inputMode = 'numeric'; num.value = p.n; num.setAttribute('aria-label', `${p.name} 至少多少`);
      num.oninput = () => { const v = parseInt(num.value, 10); if (v > 0) { p.n = Math.min(top(m), v); output(); } };
      num.onchange = () => { num.value = p.n; };
      const less = el('button', '', '−', () => set(p.n - step)), more = el('button', '', '＋', () => set(p.n + step));
      less.setAttribute('aria-label', `${p.name} 降低門檻`); more.setAttribute('aria-label', `${p.name} 提高門檻`);
      const box = el('span', 'cx-num'); box.append(less, num, more);
      r.append(box, el('span', 'muted', '以上'));
    }
    const del = el('button', 'cx-del', '✕', () => { st.pick = st.pick.filter(x => x !== p); render(); });
    del.setAttribute('aria-label', `移除 ${p.name}`);
    r.append(del);
    return r;
  }

  function chips() {
    const q = $('cxFind').value.trim(), key = q.toLowerCase().replace(/\s+/g, '');
    const free = CX.mods[st.tab].filter(m => !st.pick.some(p => p.name === m[0]));
    const show = key ? free.filter(m => (m[0] + m[4]).toLowerCase().includes(key))
      : CX.common[st.tab].map(n => find(st.tab, n)).filter(m => free.includes(m));
    const chip = m => el('button', 'cx-chip' + (danger(st.tab, m) ? ' no' : ''), (danger(st.tab, m) ? '避開 ' : '') + m[0],
      () => add(m[0], danger(st.tab, m), m[2]));
    const list = show.map(chip);
    if (key && !CX.mods[st.tab].some(m => m[0] === q) && esc(q)) list.push(el('button', 'cx-chip new', `直接找「${q}」`, () => add(q, false, null)));
    $('cxChips').replaceChildren(...list);
  }

  function output() {
    const rx = build(st), wants = st.pick.filter(p => !p.no).length;
    $('cxBar').hidden = !rx;
    $('cxAll').hidden = wants < 2;
    $('cxAll').textContent = st.all ? '全部都有才亮' : '有任一個就亮';
    $('cxOut').textContent = rx;
    $('cxWarn').textContent = rx.length > SOFT ? `${rx.length} 字，有點長。貼上後如果尾巴不見，就少選一個。` : '';
    const text = $('cxTest').value.trim(), ok = rx && text && hits(rx, text);
    $('cxRes').textContent = !text ? '' : !rx ? '先在上面選詞綴' : ok ? '✓ 這件會亮起來' : '✕ 這件不會亮';
    $('cxRes').className = ok ? 'up' : 'down';
  }

  function render() {
    $('cxTabs').replaceChildren(...tabs.map(t => {
      const b = el('button', t === st.tab ? 'on' : '', t, () => { st = work[t]; $('cxFind').value = ''; render(); });
      b.setAttribute('aria-pressed', t === st.tab);
      return b;
    }));
    $('cxRows').replaceChildren(...st.pick.map(row));
    chips(); output();
  }

  $('cxFind').oninput = chips;
  $('cxFind').onkeydown = e => { if (e.key === 'Enter' && !e.isComposing && e.target.value.trim()) $('cxChips').firstChild?.click(); };
  $('cxAll').onclick = () => { st.all = !st.all; output(); };
  $('cxCopy').onclick = () => copy(build(st));
  $('cxSave').onclick = () => {
    const t = title(st);
    const ok = store([structuredClone(st), ...load().filter(s => s.tab !== st.tab || title(s) !== t)]);
    cards(); toast(ok ? '已存到最上面，下次點一下就複製' : '瀏覽器不讓儲存');
  };
  $('cxClear').onclick = () => { st = work[st.tab] = { tab: st.tab, all: false, pick: [] }; render(); };
  $('cxTest').oninput = output;
  window.composer = { atLeast, pattern, hits, build };   // 給測試用
  cards(); render();
})();
