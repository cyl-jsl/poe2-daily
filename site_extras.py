"""網站新區塊：你的下一件升級、最賺的機制與碑牌、實況主、回饋頁。"""
import html

E = html.escape
REPO = "cyl-jsl/poe2-daily"


def _p(d, xd):
    if d is None:
        return "-"
    return f"{d:,.1f} 神聖石" if d >= 1 else f"{d * xd:,.0f} 崇高石"


def _chg(v):
    return "" if v is None else f"7 日 {v:+.0f}%"


def upgrades_html(up, xd):
    if not up or not up.get("items"):
        return ""
    rows = "".join(
        f"<tr><td>{E(u['slot'])}</td><td><b>{E(u['name'])}</b><div class='muted'>{E(u['why'])}</div></td>"
        f"<td>{_p(u['lo'], xd)}</td><td>{_p(u.get('med'), xd)}</td>"
        f"<td>{'-' if u.get('n') is None else u['n']}</td><td class='muted'>{E(u['src'])} {E(u['note'])}</td></tr>"
        for u in up["items"])
    return ("<section id='upgrades'><h2>你的下一件升級要多少錢</h2>"
            f"<p class='note'>以 {E(up['based_on'])} 為基準。官方開價是交易網站線上、有標價的掛單；最低價常是不回覆的，參考中位數。"
            "換裝後把新配置貼給 Claude，就會更新目標。商人 regex 頁有對應的「我的升級」字串。</p>"
            "<div class='tbl'><table><thead><tr><th>部位</th><th>目標</th><th>最低開價</th><th>最低 5 筆中位數</th>"
            f"<th>掛單數</th><th>來源</th></tr></thead><tbody>{rows}</tbody></table></div></section>")


def mech_html(mech, tabs, xd):
    if not mech:
        return ""
    top = max(x["score"] for x in mech) or 1
    bars = "".join(
        f"<div class='bar-row'><div class='bar-l'><b>{i + 1}. {E(x['name'])}</b> <small class='muted'>{x['n1']} 項 ≥ 1 神聖石</small></div>"
        f"<div class='bar-t'><div class='bar-f' style='width:{x['score'] / top * 100:.1f}%'></div></div>"
        f"<div class='bar-v'>{x['score']:.2f} <small class='muted'>神聖石｜"
        f"{_chg(x['chg7'])}</small></div></div>"
        f"<div class='note' style='margin:-4px 0 10px'>最值錢：" + "、".join(f"{E(tw)}（{_p(d, xd)}）" for tw, _, d in x["top"]) + "</div>"
        for i, x in enumerate(mech))
    trow = "".join(f"<span class='chip'>{E(t['name'])} <small class='muted'>{_p(t['div'], xd)}</small></span>" for t in tabs)
    return ("<section id='mech'><h2>今天最賺的輿圖機制與碑牌</h2><p class='note'>依各機制前 5 名掉落物的平均價格排序"
            "（只算估計交易額 ≥ 10 神聖石、沒被標高估的）；右邊是前 10 名的 7 日平均漲跌。這是掉落物值多少，不是每小時收益。"
            "一般碑牌 poe.ninja 沒有價格，只列傳奇碑牌。</p>"
            f"<div class='bars'>{bars}</div>" + (f"<h3>傳奇碑牌</h3><div class='chips'>{trow}</div>" if tabs else "") + "</section>")


def streamers_html(st, mine_tw="潛伏者"):
    if not st:
        return ""
    chips = "".join(f"<span class='chip'>{E(tw)} <small class='muted'>{'職業' if k == 'class' else '技能'}×{n}</small></span>"
                    for (tw, k), n in st["top"])
    rows = "".join(
        f"<tr{' class=me' if any(t == mine_tw for t, _ in v['tags']) else ''}><td>{E(v['date'])}</td><td>{E(v['ch'])}"
        f" <small class='muted'>{E(v['region'])}</small></td><td><a href='{E(v['url'])}'>{E(v['title'])}</a></td>"
        f"<td>{E('、'.join(sorted({t for t, _ in v['tags']})))}</td></tr>" for v in st["videos"])
    return ("<section id='streamers'><h2>實況主最近在玩什麼</h2>"
            f"<p class='note'>追蹤 {st['channels']} 個國內外頻道的 YouTube 公開 RSS（streamers.json 可增減），最近 {st['days']} 天的 PoE2 影片；"
            "從標題辨識升華職業與技能，標題沒寫的辨識不到。提到潛伏者的會標亮。</p>"
            f"<div class='chips'>{chips}</div><div class='tbl'><table><thead><tr><th>日期</th><th>頻道</th><th>影片</th>"
            f"<th>辨識到</th></tr></thead><tbody>{rows}</tbody></table></div></section>")


def feedback_body(fb):
    rows = "".join(f"<tr><td>{E(f['label'])}</td><td>{E(f['name'])}</td><td>{E(f['date'])}</td><td>{E(f['until'])}</td>"
                   f"<td>{'已套用' if f.get('found') else '找不到這個物品'}</td><td><a href='{E(f['url'])}'>issue</a></td></tr>"
                   for f in fb or [])
    return ("<section class='hero'><p class='eyebrow'>FEEDBACK</p><h1>漏撿了？賣不掉？</h1>"
            "<p class='lead'>選物品、按按鈕，會打開 GitHub 的新 issue 頁（要登入 GitHub），按「Submit」送出。"
            "隔天早上 8 點的排程會自動套用 14 天：漏撿的在地上用青色標亮；賣不掉的不再升級。</p></section>"
            "<section><div class='tools'><input id='fq' list='fl' placeholder='輸入中文或英文名稱'><datalist id='fl'></datalist>"
            "<button class='cp' id='miss'>回報漏撿</button><button class='cp' id='nosell'>回報賣不掉</button>"
            "<span id='fmsg' class='muted'></span></div></section>"
            "<section><h2>目前有效的回饋</h2><div class='tbl'><table><thead><tr><th>類型</th><th>物品</th><th>回報日</th>"
            f"<th>有效到</th><th>狀態</th><th></th></tr></thead><tbody>{rows or '<tr><td colspan=6>目前沒有</td></tr>'}</tbody></table></div></section>"
            "<script>fetch('data.json').then(r=>r.json()).then(d=>{const m={};d.forEach(r=>{m[r.tw]=r;m[r.en]=r});"
            "document.getElementById('fl').innerHTML=d.map(r=>`<option value=\"${r.tw}\">${r.en}</option>`).join('');"
            "const go=k=>{const r=m[document.getElementById('fq').value.trim()];const msg=document.getElementById('fmsg');"
            "if(!r){msg.textContent='找不到這個物品，請從清單選';return}"
            f"const u='https://github.com/{REPO}/issues/new?title='+encodeURIComponent('['+k+'] '+r.tw)"
            "+'&body='+encodeURIComponent('en: '+r.en+'\\n類別: '+r.cat+'\\n（由網站回饋頁產生，送出即可）');"
            "window.open(u,'_blank');msg.textContent='已開啟 GitHub，按 Submit 送出'};"
            "document.getElementById('miss').onclick=()=>go('漏撿');document.getElementById('nosell').onclick=()=>go('賣不掉')})</script>")
