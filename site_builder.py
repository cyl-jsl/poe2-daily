"""產生 GitHub Pages 網站（docs/）：首頁儀表板、全部物品、過濾器、系統架構、歷史。"""
import datetime as dt
import html
import json
import glob
import os
import shutil

import atlas_pages
import regex_builder
import site_extras
import site_system

E = html.escape
# 導覽分四組：(組名, 組的連結或 None, [(連結, 名稱)])；輿圖玩法的子項由 atlas_pages.GUIDES 補上
NAV = [("今日行情", "index.html", [("index.html", "今日行情"), ("index.html#mech", "最賺機制"), ("index.html#items", "全部物品"),
                                 ("index.html#uniques", "傳奇裝"), ("index.html#builds", "熱門職業"),
                                 ("index.html#streamers", "實況主"), ("history.html", "歷史")]),
       ("輿圖玩法", "atlas.html", [("atlas.html", "總覽")]),
       ("工具", None, [("regex.html", "商人 regex"), ("valuer.html", "估價"), ("ledger.html", "記帳"), ("index.html#filter", "過濾器")]),
       ("關於", None, [("feedback.html", "回饋"), ("system.html", "系統架構")])]
TIER_CLASS = {"T0 頂級": "t0", "T1 高價": "t1", "T2 值得撿": "t2"}


def price(div, ex_per_div):
    if div is None:
        return "-"
    if div >= 1:
        return f"{div:,.1f} <small>神聖石</small>"
    ex = div * ex_per_div
    return f"{ex:,.1f} <small>崇高石</small>" if ex >= 0.1 else f"{ex:.2f} <small>崇高石</small>"


def chg(v):
    if v is None:
        return '<span class="muted">-</span>'
    cls = "up" if v > 0 else "down" if v < 0 else "muted"
    return f'<span class="{cls}">{v:+.0f}%</span>'


def badge(r, ex_per_div):
    b = _badge(r, ex_per_div)
    return b + (f" <small class='muted'>{E(r['stale'][5:])}</small>" if r.get("stale") else "")


def _badge(r, ex_per_div):
    f = r.get("flag")
    if r["id"] in ("divine", "exalted", "chaos"):
        return '<span class="badge base">基準通貨</span>'
    if f == "相符":
        return f'<span class="badge ok">官方 {price(r["off"], ex_per_div)}</span>'
    if f in ("高估", "低估"):
        return f'<span class="badge warn">⚠ {f}｜官方 {price(r["off"], ex_per_div)}</span>'
    if f == "掛單少":
        return f'<span class="badge thin">掛單少｜官方 {price(r["off"], ex_per_div)}</span>'
    if f == "無掛單":
        return '<span class="badge thin">官方無掛單</span>'
    if f == "不在兌換所":
        return '<span class="badge na">不在兌換所</span>'
    return '<span class="badge na">未驗證</span>'


def page(title, body, active, updated):
    nav = ""
    for name, href, items in NAV:
        if name == "輿圖玩法":
            items = items + [(f, t) for f, t, _fn, _d in atlas_pages.GUIDES.values()]
        on = active == name or any(t == active for _h, t in items)
        head = (f"<a class='nv-t{' on' if on else ''}' href='{href}'>{name}</a>" if href
                else f"<button type='button' class='nv-t{' on' if on else ''}'>{name}</button>")
        nav += (f"<div class='nv'>{head}<div class='nv-m'>"
                + "".join(f"<a href='{h}'{' class=on' if t == active else ''}>{t}</a>" for h, t in items) + "</div></div>")
    return (f"<!DOCTYPE html><html lang='zh-Hant'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{E(title)}｜PoE2 每日行情</title><link rel='icon' type='image/svg+xml' href='icons/favicon.svg'><link rel='stylesheet' href='style.css'></head><body>"
            f"<header class='top'><div class='wrap bar'><a class='brand' href='index.html'>"
            f"<span class='gem'></span>PoE2 每日行情</a><input type='checkbox' id='nvT' class='nv-c' aria-label='開關選單'><label for='nvT' class='nv-b'>選單</label>"
            f"<nav>{nav}</nav></div></header>"
            f"<main class='wrap'>{body}</main>"
            f"<footer class='wrap foot'>更新於 {E(updated)}（台灣時間）｜資料：poe.ninja 經濟 API、官方交易所線上掛單"
            f"｜只讀資料，不密語、不交易｜<a href='https://github.com/cyl-jsl/poe2-daily'>原始碼</a></footer>"
            f"</body></html>")


def table(rows, ex_per_div, cols=("item", "cat", "ninja", "official", "chg")):
    head = {"item": "物品", "cat": "類別", "ninja": "poe.ninja", "official": "官方驗證", "chg": "7 日"}
    out = ["<div class='tbl'><table><thead><tr>" + "".join(f"<th>{head[c]}</th>" for c in cols) + "</tr></thead><tbody>"]
    for r in rows:
        cell = {"item": f"<b>{E(r['tw'])}</b><br><small class='muted'>{E(r['en'])}</small>",
                "cat": f"<span class='cat'>{E(r['cat'])}</span>", "ninja": price(r["div"], ex_per_div),
                "official": badge(r, ex_per_div), "chg": chg(r.get("chg7"))}
        out.append("<tr>" + "".join(f"<td class='c-{c}'>{cell[c]}</td>" for c in cols) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def kpi(label, value, sub=""):
    return f"<div class='kpi'><div class='k-l'>{label}</div><div class='k-v'>{value}</div><div class='k-s'>{sub}</div></div>"


def index_html(ctx, cfg, updated):
    rows, xd = ctx["rows"], ctx["ex_per_div"]
    by = {r["id"]: r for r in rows}
    pick = lambda ids: [by[i] for i in ids if i in by]
    fs = ctx.get("filter_summary", {})
    tw = {r["en"]: r["tw"] for r in rows}
    b = [f"<section class='hero'><p class='eyebrow'>{E(ctx['league'])}｜國際服</p>"
         f"<h1>今天地上什麼值得撿</h1><p class='lead'>每天早上 8 點自動整理 poe.ninja 行情，用官方交易所掛單交叉驗證，"
         f"再轉成疊加在 NeverSink 上的物品過濾器。</p><div class='kpis'>"
         + kpi("1 神聖石", f"{xd:,.0f}", f"崇高石｜= {ctx['rates'].get('chaos', 0):.1f} 混沌石")
         + kpi("追蹤物品", f"{len(rows)}", "14 類可堆疊物品")
         + kpi("官方驗證", f"{ctx['n_ok']}", f"項｜{ctx['flagged']} 項對不上｜{E(ctx['vstatus'])}")
         + kpi("過濾器升級", f"{sum(v for k, v in fs.items() if k.startswith('T'))}",
               f"T0 {fs.get('T0 頂級', 0)}｜T1 {fs.get('T1 高價', 0)}｜T2 {fs.get('T2 值得撿', 0)}")
         + "</div></section>"]

    b.append(site_extras.upgrades_html(ctx.get("upgrades"), xd))
    b.append(site_extras.mech_html(ctx.get("mech"), ctx.get("tablets", []), xd))
    w = pick(ctx["watch"])
    if w:
        b.append("<section><h2>關注清單</h2><p class='note'>在 watchlist.json 增減。</p>" + table(w, xd) + "</section>")
    b.append("<section><h2>最值錢 20 項</h2><p class='note'>地上看到一定要撿。標 ⚠ 的表示 poe.ninja 跟官方掛單差超過 2 倍，請以官方為準。</p>"
             + table(pick(ctx["top"]), xd) + "</section>")
    b.append("<section class='two'><div><h2>7 日漲最多</h2><p class='note'>相對神聖石計算；已排除官方掛單對不上的。</p>"
             + table(pick(ctx["up"]), xd, ("item", "ninja", "official", "chg")) + "</div><div><h2>7 日跌最多</h2>"
             "<p class='note'>相對神聖石計算。手上有的話考慮早點賣。</p>"
             + table(pick(ctx["down"]), xd, ("item", "ninja", "chg")) + "</div></section>")

    tiers = ctx.get("filter_tiers", {})
    cards = []
    for name, lo in (("T0 頂級", "≥ 20 神聖石"), ("T1 高價", "≥ 2 神聖石"), ("T2 值得撿", f"≥ {ctx.get('t2_ex', 20):g} 崇高石")):
        names = tiers.get(name, [])
        chips = "".join(f"<span class='chip'>{E(tw.get(n, n))}</span>" for n in names[:60])
        more = f"<span class='chip muted'>…還有 {len(names) - 60} 項</span>" if len(names) > 60 else ""
        cards.append(f"<div class='tier {TIER_CLASS[name]}'><div class='tier-h'><span class='lbl'>{name}</span>"
                     f"<span class='muted'>{lo}｜{fs.get(name, 0)} 項</span></div><div class='chips'>{chips}{more}</div></div>")
    b.append("<section id='filter'><h2>今天的過濾器疊加規則</h2><p class='note'>只把今天值錢的物品升級，不隱藏任何東西；"
             "被官方驗證為「高估」的不升級。未切割寶石依等級另外判斷。</p>" + "".join(cards)
             + "<div class='how'><b>怎麼用</b><ol><li>第一次使用請照 <a href='https://github.com/cyl-jsl/poe2-daily#安裝給所有人'>安裝說明</a>，會產生 <code>Humber.filter</code>。</li>"
               "<li>遊戲「選項 → 遊戲 → 物品過濾器」選 Humber；更新後重新選一次就會套用。</li>"
               "<li>只要規則檔：<a href='overlay.filter'>overlay.filter</a></li></ol></div></section>")

    b.append(uniques_html(ctx.get("uniques"), ctx["m"] if "m" in ctx else {}))
    b.append(builds_html(ctx.get("builds"), cfg.get("my_class")))
    b.append(site_extras.streamers_html(ctx.get("streamers")))

    cats = sorted({r["cat"] for r in rows})
    opts = "".join(f"<option>{E(c)}</option>" for c in cats)
    b.append("<section id='items'><h2>全部物品</h2><div class='tools'><input id='q' placeholder='搜尋中文或英文名稱'>"
             f"<select id='cat'><option value=''>全部類別</option>{opts}</select>"
             "<select id='vf'><option value=''>全部驗證狀態</option><option>相符</option><option>高估</option><option>低估</option>"
             "<option>掛單少</option><option>未驗證</option></select><span id='cnt' class='muted'></span></div>"
             "<div class='tbl'><table id='all'><thead><tr><th data-k='tw'>物品</th><th data-k='cat'>類別</th>"
             "<th data-k='div'>poe.ninja ▾</th><th data-k='flag'>官方驗證</th><th data-k='chg7'>7 日</th>"
             "<th data-k='vol'>估計交易額</th></tr></thead><tbody></tbody></table></div></section>")
    b.append(f"<script>const XD={xd};</script><script src='app.js'></script>")
    return page("今日行情", "".join(b), "今日行情", updated)


def uniques_html(us, m):
    if not us:
        return ""
    tw = lambda n: m.get(n, n)
    def card(cls, label, note, items, key):
        rows = "".join(
            f"<div class='u-row'><div><b>{E(tw(i['base']))}</b> <small class='muted'>{E(i['base'])}</small></div>"
            f"<div class='u-names'>" + "、".join(f"{E(tw(n))} <small class='muted'>{v:,.1f}</small>" for n, v in i['names'][:4])
            + f"</div><div class='u-v'>{i[key]:,.1f} <small>神聖石</small></div></div>" for i in items)
        return (f"<div class='tier {cls}'><div class='tier-h'><span class='lbl'>{label}</span>"
                f"<span class='muted'>{note}｜{len(items)} 種基底</span></div>{rows}</div>")
    return ("<section id='uniques'><h2>傳奇裝備：地上看到哪些要撿</h2><p class='note'>"
            "傳奇裝備在地上只看得到基底名稱，所以用基底判斷。T0／T1 是這個基底上所有傳奇都值錢，不用鑑定直接撿；"
            "「可能值錢」是同基底有貴有便宜，撿起來鑑定看看。符煉／符鍛版本是做出來的，地上不會掉，不列入。</p>"
            + card("t0", "T0 傳奇", "所有傳奇都 ≥ 20 神聖石", us["t0"], "lo")
            + card("t1", "T1 傳奇", "所有傳奇都 ≥ 2 神聖石", us["t1"], "lo")
            + card("um", "可能值錢", "至少一件 ≥ 2 神聖石，鑑定看看", us["maybe"], "hi") + "</section>")


def builds_html(bs, mine):
    if not bs or not bs.get("classes"):
        return ""
    top = max(c["pct"] for c in bs["classes"])
    bars = []
    for c in bs["classes"]:
        arrow = "▲" if c["trend"] > 0 else "▼" if c["trend"] < 0 else "•"
        cls = "up" if c["trend"] > 0 else "down" if c["trend"] < 0 else "muted"
        d = c.get("delta")
        dtxt = f"{d:+.1f} 百分點" if d is not None else ""
        me = " me" if c["en"] == mine else ""
        bars.append(f"<div class='bar-row{me}'><div class='bar-l'><b>{E(c['tw'])}</b> <small class='muted'>{E(c['en'])}</small>"
                    f"{'<span class=chip>你</span>' if me else ''}</div><div class='bar-t'><div class='bar-f' "
                    f"style='width:{c['pct'] / top * 100:.1f}%'></div></div><div class='bar-v'>{c['pct']:.1f}% "
                    f"<span class='{cls}'>{arrow}</span> <small class='muted'>{dtxt}</small></div></div>")
    since = f"；百分點變化相對 {bs['prev_date']}" if bs.get("prev_date") else ""
    return (f"<section id='builds'><h2>熱門職業</h2><p class='note'>poe.ninja 收錄的 {bs['total']:,} 個角色，前 10 名升華職業占比；"
            f"箭頭是 poe.ninja 標的近期走勢{since}。玩的人越多，該職業核心裝備與寶石的需求越大。"
            f"技能與實況主構築請看 <a href='https://poe.ninja/poe2/builds/{E(bs.get('url') or '')}'>poe.ninja 構築頁</a>。</p>"
            f"<div class='bars'>{''.join(bars)}</div></section>")


VALUER_BODY = (
    "<section class='hero'><p class='eyebrow'>VALUER</p><h1>貼上物品，馬上估價</h1>"
    "<p class='lead'>在遊戲裡把滑鼠移到物品上按 <code>Ctrl+C</code>（稀有裝備建議按 <code>Ctrl+Alt+C</code>，會多出詞綴階層），"
    "貼到下面。可以連續貼很多件，會一起算。全部在你的瀏覽器裡計算，不會上傳。</p></section>"
    "<section><textarea id='in' rows='10' placeholder='物品種類: 可堆疊通貨&#10;稀有度: 通貨&#10;神聖石&#10;--------&#10;堆疊數量: 12 / 20'></textarea>"
    "<div class='tools'><button class='cp' id='clr'>清空</button><span class='muted'>可堆疊物品用今日行情估價；稀有裝備依關鍵詞綴與階層判斷值不值得查價。</span></div>"
    "<div id='sum'></div><div id='out'></div></section>"
    "<section><div class='how'><b>稀有裝備怎麼判斷</b><ol>"
    "<li>看有沒有值錢的詞綴：跑速 ≥25%、技能等級 +2、生命 ≥100、高抗性、精魂、攻速、高額點傷等，各有權重。</li>"
    "<li>用 Ctrl+Alt+C 複製時，T1 詞綴另外加分。</li>"
    "<li>分數高的標「值得查價」，再拿去交易網站查實際行情。"
    "這是粗略篩選，不是價格；它不認得某些構築專用的組合。</li></ol></div></section>"
    "<script>const XD={XD};</script><script src='valuer.js'></script>")


LEDGER_BODY = (
    "<section class='hero'><h1>記帳</h1><p class='lead'>打完一輪，把掉落填進來，用今天行情算出你自己的每小時收益。"
    "紀錄只存在這台瀏覽器。</p></section>"
    "<section id='lg'><div class='lg-top'>"
    "<label>玩法<select id='lg-m'></select></label>"
    "<label>打了幾張<input id='lg-maps' type='number' min='1' inputmode='numeric'></label>"
    "<label>花了幾分鐘<span><input id='lg-min' type='number' min='0' step='0.1' inputmode='decimal'><button class='cp' id='lg-timer'>計時</button></span></label>"
    "<label>成本<input id='lg-cost' type='number' min='0' step='0.01' inputmode='decimal' placeholder='神聖石'></label>"
    "<label>賣裝備等其他收入<input id='lg-extra' type='number' min='0' step='0.01' inputmode='decimal' placeholder='神聖石'></label></div>"
    "<input id='lg-q' list='lg-dl' autocomplete='off' placeholder='輸入掉落物名稱，或在遊戲裡對物品按 Ctrl+C 後直接貼到這頁'><datalist id='lg-dl'></datalist>"
    "<div id='lg-chips'></div><div id='lg-items'></div><div id='lg-sum'></div>"
    "<div class='tools'><button class='cp' id='lg-save'>存這一輪</button><button class='cp' id='lg-clear'>清空</button><span class='muted' id='lg-msg'></span></div></section>"
    "<section><h2>我的每小時收益</h2><div id='lg-log'></div></section>"
    "<script>const XD={XD},MECHS={MECHS};</script><script src='ledger.js'></script>")


def ledger_body(ctx):
    mechs = [[k, g[1]] for k, g in atlas_pages.GUIDES.items()] + [["Other", "其他"]]
    return LEDGER_BODY.replace("{XD}", str(ctx["ex_per_div"])).replace("{MECHS}", json.dumps(mechs, ensure_ascii=False))


def history_html(site, updated):
    days = sorted((f[:10] for f in os.listdir(site) if f[:4].isdigit() and f.endswith(".html")), reverse=True)
    items = "".join(f"<li><a href='{d}.html'>{d}</a></li>" for d in days)
    body = f"<section><h1>歷史報告</h1><p class='note'>每天一份，保留原始表格版。</p><ul class='days'>{items}</ul></section>"
    return page("歷史", body, "歷史", updated)


def data_json(ctx):
    keep = ("id", "tw", "en", "cat", "div", "chg7", "vol", "flag", "off", "off_n", "stale")
    return json.dumps([{k: r.get(k) for k in keep} for r in ctx["rows"]], ensure_ascii=False, separators=(",", ":"))


def publish(root, today, report_page, ctx, cfg):
    site = os.path.join(root, "docs")
    os.makedirs(site, exist_ok=True)
    updated = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    here = os.path.dirname(os.path.abspath(__file__))
    files = {
        ".nojekyll": "",
        f"{today}.html": report_page,
        "data.json": data_json(ctx),
        "style.css": open(os.path.join(here, "web", "style.css"), encoding="utf-8").read(),
        "valuer.js": open(os.path.join(here, "web", "valuer.js"), encoding="utf-8").read(),
        "valuer.html": page("估價", VALUER_BODY.replace("{XD}", str(ctx["ex_per_div"])), "估價", updated),
        "ledger.js": open(os.path.join(here, "web", "ledger.js"), encoding="utf-8").read(),
        "ledger.html": page("記帳", ledger_body(ctx), "記帳", updated),
        "composer.js": open(os.path.join(here, "web", "composer.js"), encoding="utf-8").read(),
        "expedition.js": open(os.path.join(here, "web", "expedition.js"), encoding="utf-8").read(),
        "app.js": open(os.path.join(here, "web", "app.js"), encoding="utf-8").read(),
        "index.html": index_html(ctx, cfg, updated),
        "regex.html": page("商人 regex", regex_builder.page_body(ctx), "商人 regex", updated),
        "feedback.html": page("回饋", site_extras.feedback_body(ctx.get("feedback")), "回饋", updated),
        "system.html": page("系統架構", site_system.body(ctx, cfg), "系統架構", updated),
    }
    files.update({f: page(t, body, "輿圖玩法", updated) for f, t, body in atlas_pages.pages(ctx)})
    for name, text in files.items():
        open(os.path.join(site, name), "w", encoding="utf-8", newline="\n").write(text)
    shutil.copytree(os.path.join(here, "web", "icons"), os.path.join(site, "icons"), dirs_exist_ok=True)
    for f in glob.glob(os.path.join(here, "web", "atlas-*.*")):  # 各玩法頁自己的 js / css
        shutil.copy(f, site)
    open(os.path.join(site, "history.html"), "w", encoding="utf-8").write(history_html(site, updated))
