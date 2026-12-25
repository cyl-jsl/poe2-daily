// 估價頁：貼上遊戲裡 Ctrl+C（或 Ctrl+Alt+C）複製的物品文字，算可堆疊物品總值，並判斷稀有裝備值不值得查價。
(async () => {
  const rows = await (await fetch('data.json')).json();
  const by = new Map();
  rows.forEach(r => { by.set(r.tw, r); by.set(r.en.toLowerCase(), r); });
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const fmt = d => d >= 1 ? `${d.toLocaleString(undefined,{maximumFractionDigits:1})} 神聖石` : `${(d*XD).toFixed(d*XD >= 0.1 ? 1 : 2)} 崇高石`;

  // 稀有裝備：值錢詞綴（數值門檻參考常見高階）
  const GOOD = [
    [/增加(2[5-9]|3\d)%移動速度/, '跑速 ≥25%', 3],
    [/技能的等級\+[2-9]|\+[2-9]全部\D*技能等級/, '技能等級 +2 以上', 3],
    [/技能的等級\+1(?!\d)|\+1全部\D*技能等級/, '技能等級 +1', 1],
    [/\+(1[0-9]\d|2\d\d)最大生命/, '生命 ≥100', 2],
    [/\+(3[5-9]|4\d)%(火焰|冰冷|閃電)抗性/, '單抗 ≥35%', 1],
    [/\+(1[2-9]|2\d)%全元素抗性/, '全抗 ≥12%', 2],
    [/\+(2[0-9]|3\d|4\d)%混沌抗性/, '混沌抗 ≥20%', 2],
    [/增加(1[5-9]|2\d)%攻擊速度/, '攻擊速度 ≥15%', 2],
    [/增加(2\d|3\d)%施法速度/, '施法速度 ≥20%', 2],
    [/增加([3-9]\d)%暴擊傷害加成|暴擊傷害加成增加([3-9]\d)%/, '暴擊傷害高', 2],
    [/\+(3\d|[4-9]\d)精魂/, '精魂 ≥30', 3],
    [/增加(1[5-9]|2\d)%找到的物品稀有度/, '物品稀有度 ≥15%', 1],
    [/攻擊附加\d+至(2\d|[3-9]\d)\D*閃電傷害|攻擊附加\d+至([3-9]\d)\D*(火焰|冰冷)傷害/, '高額元素點傷', 2],
    [/增加([7-9]\d|1\d\d)%攻擊元素傷害/, '攻擊元素傷害 ≥70%', 2],
    [/增加([7-9]\d|1\d\d)%法術傷害/, '法術傷害 ≥70%', 2],
    [/偏斜值/, '偏斜', 1],
    [/每個被擊殺的敵人，獲得\d+魔力/, '擊殺回魔', 1],
  ];

  function parseBlocks(text) {
    return text.replace(/\r/g, '').split(/(?=^物品種類[:：]|^Item Class:)/m).map(s => s.trim()).filter(s => /稀有度[:：]|Rarity:/.test(s));
  }

  function analyse(block) {
    const lines = block.split('\n').map(s => s.trim());
    const ri = lines.findIndex(l => /^(稀有度|Rarity)[:：]/.test(l));
    const rarity = lines[ri].split(/[:：]/)[1].trim();
    const head = [];
    for (let i = ri + 1; i < lines.length && !lines[i].startsWith('--------'); i++) head.push(lines[i]);
    const stack = +(block.match(/(堆疊數量|Stack Size)[:：]\s*([\d,]+)/)?.[2] || '1').replace(/,/g, '');
    let name = head[0] || '';
    if (/^未切割的/.test(name)) { const lv = block.match(/等級[:：]\s*(\d+)/); if (lv) name = `${name}（等級 ${lv[1]}）`; }
    const cls = (lines[0].split(/[:：]/)[1] || '').trim();
    if (/^(稀有|Rare)$/.test(rarity)) return rare(block, head, cls);
    if (/^(傳奇|Unique)$/.test(rarity)) return {kind: 'unique', name: head.join(' '), cls};
    if (/^(魔法|普通|Magic|Normal)$/.test(rarity) && !by.has(name)) return {kind: 'junk', name: head.join(' '), cls, rarity};
    const r = by.get(name) || by.get(name.toLowerCase());
    return r ? {kind: 'stack', name: r.tw, en: r.en, stack, unit: r.div, total: r.div * stack, flag: r.flag}
             : {kind: 'unknown', name, cls, stack};
  }

  function rare(block, head, cls) {
    const hits = [];
    let score = 0;
    const clean = block.replace(/\(\d+(\.\d+)?-\d+(\.\d+)?\)/g, '');  // Ctrl+Alt+C 的數值範圍
    for (const [re, label, w] of GOOD) if (re.test(clean)) { hits.push(label); score += w; }
    const tiers = [...block.matchAll(/(階層|Tier)[:：]\s*(\d+)/g)].map(m => +m[2]);
    const t1 = tiers.filter(t => t === 1).length, t2 = tiers.filter(t => t === 2).length;
    if (tiers.length) score += t1 * 1.5 + t2 * 0.5;
    const ilvl = +(block.match(/物品等級[:：]\s*(\d+)/)?.[1] || 0);
    let verdict = score >= 6 ? ['go', '值得查價'] : score >= 3 ? ['maybe', '可能值錢，順手查'] : ['no', '直接賣商人'];
    return {kind: 'rare', name: head.join(' '), cls, hits, score, t1, t2, tiers: tiers.length, ilvl, verdict};
  }

  function render() {
    const items = parseBlocks($('in').value).map(analyse);
    const stacks = items.filter(i => i.kind === 'stack');
    const total = stacks.reduce((s, i) => s + i.total, 0);
    $('sum').innerHTML = items.length ? `<div class='kpis'>
      <div class='kpi'><div class='k-l'>可堆疊物品總值</div><div class='k-v'>${fmt(total)}</div><div class='k-s'>${stacks.length} 項｜≈ ${(total*XD).toLocaleString(undefined,{maximumFractionDigits:0})} 崇高石</div></div>
      <div class='kpi'><div class='k-l'>稀有裝備</div><div class='k-v'>${items.filter(i=>i.kind==='rare').length}</div><div class='k-s'>值得查價 ${items.filter(i=>i.kind==='rare'&&i.verdict[0]==='go').length} 件</div></div>
      <div class='kpi'><div class='k-l'>其他</div><div class='k-v'>${items.filter(i=>!['stack','rare'].includes(i.kind)).length}</div><div class='k-s'>傳奇、查不到、白裝藍裝</div></div></div>` : '';
    const out = items.map(i => {
      if (i.kind === 'stack') return `<tr><td><b>${esc(i.name)}</b><br><small class='muted'>${esc(i.en)}</small></td><td>${i.stack}</td><td>${fmt(i.unit)}</td><td><b>${fmt(i.total)}</b>${i.flag==='高估'?' <span class="badge warn">⚠ 官方較低</span>':''}</td></tr>`;
      if (i.kind === 'rare') return `<tr><td><b>${esc(i.name)}</b><br><small class='muted'>${esc(i.cls)}${i.ilvl?`｜物品等級 ${i.ilvl}`:''}${i.tiers?`｜T1×${i.t1} T2×${i.t2}`:''}</small></td><td colspan=2>${i.hits.map(h=>`<span class='chip'>${esc(h)}</span>`).join(' ') || '<span class="muted">沒有關鍵詞綴</span>'}</td><td><span class='badge ${i.verdict[0]==='go'?'ok':i.verdict[0]==='maybe'?'warn':'na'}'>${i.verdict[1]}</span></td></tr>`;
      if (i.kind === 'unique') return `<tr><td><b>${esc(i.name)}</b><br><small class='muted'>傳奇｜${esc(i.cls)}</small></td><td colspan=2 class='muted'>傳奇裝備價差很大，這裡不估</td><td><span class='badge na'>另外查</span></td></tr>`;
      if (i.kind === 'junk') return `<tr><td>${esc(i.name)}<br><small class='muted'>${esc(i.rarity)}｜${esc(i.cls)}</small></td><td colspan=2 class='muted'>非稀有裝備</td><td><span class='badge na'>直接賣商人</span></td></tr>`;
      return `<tr><td>${esc(i.name)}</td><td>${i.stack}</td><td colspan=2 class='muted'>行情資料裡沒有這項</td></tr>`;
    }).join('');
    $('out').innerHTML = out ? `<div class='tbl'><table><thead><tr><th>物品</th><th>數量／關鍵詞綴</th><th>單價</th><th>總值／判斷</th></tr></thead><tbody>${out}</tbody></table></div>` : '';
  }
  $('in').oninput = render;
  $('clr').onclick = () => { $('in').value = ''; render(); };
  render();
})();
