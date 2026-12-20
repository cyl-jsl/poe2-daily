(async () => {
  const tb = document.querySelector('#all tbody'); if (!tb) return;
  const rows = await (await fetch('data.json')).json();
  const q = document.getElementById('q'), cat = document.getElementById('cat'), vf = document.getElementById('vf'), cnt = document.getElementById('cnt');
  let key = 'div', dir = -1;
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const price = d => d == null ? '-' : d >= 1 ? `${d.toLocaleString(undefined,{maximumFractionDigits:1})} <small>神聖石</small>` : `${(d*XD).toFixed(d*XD >= 0.1 ? 1 : 2)} <small>崇高石</small>`;
  const chg = v => v == null ? '<span class="muted">-</span>' : `<span class="${v>0?'up':v<0?'down':'muted'}">${v>0?'+':''}${Math.round(v)}%</span>`;
  const badge = r => {
    if (['divine','exalted','chaos'].includes(r.id)) return '<span class="badge base">基準通貨</span>';
    const f = r.flag, o = r.off != null ? price(r.off) : '';
    if (f === '相符') return `<span class="badge ok">官方 ${o}</span>`;
    if (f === '高估' || f === '低估') return `<span class="badge warn">⚠ ${f}｜官方 ${o}</span>`;
    if (f === '掛單少') return `<span class="badge thin">掛單少｜官方 ${o}</span>`;
    if (f === '無掛單') return '<span class="badge thin">官方無掛單</span>';
    if (f === '不在兌換所') return '<span class="badge na">不在兌換所</span>';
    return '<span class="badge na">未驗證</span>';
  };
  const draw = () => {
    const s = q.value.trim().toLowerCase();
    let list = rows.filter(r => (!s || r.tw.toLowerCase().includes(s) || r.en.toLowerCase().includes(s))
      && (!cat.value || r.cat === cat.value) && (!vf.value || (vf.value === '未驗證' ? !r.flag : r.flag === vf.value)));
    list.sort((a, b) => { const x = a[key], y = b[key]; if (x == null) return 1; if (y == null) return -1;
      return (typeof x === 'string' ? x.localeCompare(y, 'zh-Hant') : x - y) * dir; });
    cnt.textContent = `${list.length} / ${rows.length} 項`;
    tb.innerHTML = list.slice(0, 400).map(r => `<tr><td><b>${esc(r.tw)}</b><br><small class="muted">${esc(r.en)}</small></td>
      <td><span class="cat">${esc(r.cat)}</span></td><td class="c-ninja">${price(r.div)}</td><td>${badge(r)}${r.stale ? ` <small class="muted">${r.stale.slice(5)}</small>` : ''}</td>
      <td class="c-chg">${chg(r.chg7)}</td><td class="c-ninja">${r.vol ? price(r.vol) : '-'}</td></tr>`).join('');
  };
  document.querySelectorAll('#all th[data-k]').forEach(th => th.onclick = () => {
    const k = th.dataset.k; dir = key === k ? -dir : (k === 'tw' || k === 'cat' ? 1 : -1); key = k;
    document.querySelectorAll('#all th[data-k]').forEach(h => h.textContent = h.textContent.replace(/ [▾▴]$/, ''));
    th.textContent += dir < 0 ? ' ▾' : ' ▴'; draw();
  });
  [q, cat, vf].forEach(el => el.oninput = draw); draw();
})();
